// Clouds that grow, scatter light and can be seen from inside or below, and the northern lights. Called from vistaclouds.py.
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <functional>
#include <thread>
#include <vector>
using namespace std;

static const int THREADS = max(1, (int)thread::hardware_concurrency() - 4);

static void parallel(long n, const function<void(long)> &work) {
  atomic<long> next(0);
  vector<thread> pool;
  for (int i = 0; i < THREADS; i++)
    pool.emplace_back([&] { for (long j; (j = next++) < n;) work(j); });
  for (auto &t : pool) t.join();
}
static inline float sat(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static inline float lerp(float a, float b, float t) { return a + (b - a) * t; }
static inline float step(float a, float b, float x) { float t = sat((x - a) / (b - a)); return t * t * (3 - 2 * t); }

static inline uint32_t mix(int x, int y, int z, uint32_t s) {
  uint32_t h = s * 0x9e3779b1u + uint32_t(x) * 0x8da6b343u + uint32_t(y) * 0xd8163841u + uint32_t(z) * 0xcb1ab31fu;
  h ^= h >> 15; h *= 0x2c1b3c6du; h ^= h >> 12; h *= 0x297a2d39u; h ^= h >> 15;
  return h;
}
static inline float unit(uint32_t h) { return (h >> 8) * (1.f / 16777216.f); }

static inline float slope(uint32_t h, float x, float y, float z) {
  static const float g[16][3] = {{1,1,0},{-1,1,0},{1,-1,0},{-1,-1,0},{1,0,1},{-1,0,1},{1,0,-1},{-1,0,-1},
                                 {0,1,1},{0,-1,1},{0,1,-1},{0,-1,-1},{1,1,0},{-1,1,0},{0,-1,1},{0,-1,-1}};
  const float *v = g[(h >> 7) & 15];
  return v[0] * x + v[1] * y + v[2] * z;
}
static float perlin(float x, float y, float z, uint32_t s) {
  float X = floorf(x), Y = floorf(y), Z = floorf(z);
  int i = (int)X, j = (int)Y, k = (int)Z;
  float a = x - X, b = y - Y, c = z - Z;
  auto ease = [](float t) { return t * t * t * (t * (t * 6 - 15) + 10); };
  float u = ease(a), v = ease(b), w = ease(c);
  auto edge = [&](int dy, int dz) {
    return lerp(slope(mix(i, j + dy, k + dz, s), a, b - dy, c - dz),
                slope(mix(i + 1, j + dy, k + dz, s), a - 1, b - dy, c - dz), u);
  };
  return lerp(lerp(edge(0, 0), edge(1, 0), v), lerp(edge(0, 1), edge(1, 1), v), w);
}
static float cells(float x, float y, float z, uint32_t s, float *id = nullptr, float *second = nullptr) {
  int i = floorf(x), j = floorf(y), k = floorf(z);
  float best = 9, next = 9;
  uint32_t who = 0;
  for (int c = -1; c <= 1; c++) for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) {
    uint32_t h = mix(i + a, j + b, k + c, s);
    float dx = i + a + unit(h) - x, dy = j + b + unit(h * 0x9e3779b1u + 77u) - y, dz = k + c + unit(h * 0x85ebca6bu + 1777u) - z;
    float d = dx * dx + dy * dy + dz * dz;
    if (d < best) { next = best; best = d; who = h; } else if (d < next) next = d;
  }
  if (id) *id = unit(who * 0xc2b2ae35u + 5u);
  if (second) *second = sqrtf(next);
  return sqrtf(best);
}

// ---------------------------------------------------------------- Growing clouds
// Moist air on a staggered grid, periodic in x and y with a rigid floor and lid. `at` is 0 for cell centres and
// 1, 2 or 3 for the faces that carry u, v and w.
struct Air {
  int nx, ny, nz;
  inline float get(const float *f, int i, int j, int k, int at) const {
    if (at == 3) { if (k <= 0 || k >= nz) return 0; } else k = min(max(k, 0), nz - 1);
    return f[(size_t(k) * ny + j) * nx + i];
  }
  inline float look(const float *f, float x, float y, float z, int at, float *low = nullptr, float *high = nullptr) const {
    x -= at == 1 ? 0 : .5f; y -= at == 2 ? 0 : .5f; z -= at == 3 ? 0 : .5f;
    float X = floorf(x), Y = floorf(y), Z = floorf(z), a = x - X, b = y - Y, c = z - Z;
    int i = ((int)X % nx + nx) % nx, j = ((int)Y % ny + ny) % ny, k = (int)Z, i1 = (i + 1) % nx, j1 = (j + 1) % ny;
    float p[8] = {get(f, i, j, k, at), get(f, i1, j, k, at), get(f, i, j1, k, at), get(f, i1, j1, k, at),
                  get(f, i, j, k + 1, at), get(f, i1, j, k + 1, at), get(f, i, j1, k + 1, at), get(f, i1, j1, k + 1, at)};
    if (low) { *low = *min_element(p, p + 8); *high = *max_element(p, p + 8); }
    return lerp(lerp(lerp(p[0], p[1], a), lerp(p[2], p[3], a), b), lerp(lerp(p[4], p[5], a), lerp(p[6], p[7], a), b), c);
  }
};
// Carry each field along the wind. The backward pass corrects the blur so rising bubbles keep crisp edges.
extern "C" void advect(int nx, int ny, int nz, float c, const float *u, const float *v, const float *w, int count, const float **in, float **out, const int *at) {
  Air g{nx, ny, nz};
  size_t n = size_t(nx) * ny * nz;
  auto trace = [&](float x, float y, float z, float s, float &X, float &Y, float &Z) {
    float mx = x - .5f * s * g.look(u, x, y, z, 1), my = y - .5f * s * g.look(v, x, y, z, 2), mz = min(max(z - .5f * s * g.look(w, x, y, z, 3), 0.f), (float)nz);
    X = x - s * g.look(u, mx, my, mz, 1); Y = y - s * g.look(v, mx, my, mz, 2); Z = min(max(z - s * g.look(w, mx, my, mz, 3), 0.f), (float)nz);
  };
  vector<float> once(n), low(n), high(n);
  for (int f = 0; f < count; f++) {
    float ox = at[f] == 1 ? 0 : .5f, oy = at[f] == 2 ? 0 : .5f, oz = at[f] == 3 ? 0 : .5f;
    parallel(nz, [&](long k) { for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) {
      size_t q = (size_t(k) * ny + j) * nx + i;
      float X, Y, Z;
      trace(i + ox, j + oy, k + oz, c, X, Y, Z);
      once[q] = g.look(in[f], X, Y, Z, at[f], &low[q], &high[q]);
    } });
    parallel(nz, [&](long k) { for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) {
      size_t q = (size_t(k) * ny + j) * nx + i;
      float X, Y, Z;
      trace(i + ox, j + oy, k + oz, -c, X, Y, Z);
      out[f][q] = at[f] == 3 && k == 0 ? 0 : min(max(once[q] + .5f * (in[f][q] - g.look(once.data(), X, Y, Z, at[f])), low[q]), high[q]);
    } });
  }
}
// Condense water where the air is saturated. Returns liquid water and buoyancy.
extern "C" void condense(int nx, int ny, int nz, const float *heat, const float *water, const float *exner, const float *pressure, const float *heat0, const float *water0, float *liquid, float *lift) {
  const float latent = 2.5e6f, cp = 1004.f;
  parallel(nz, [&](long k) {
    for (size_t q = size_t(k) * ny * nx, e = q + size_t(ny) * nx; q < e; q++) {
      float T = heat[q] * exner[k], l = 0;
      for (int it = 0; it < 3; it++) {
        float t = T + latent / cp * l, vapour = 611.2f * expf(17.67f * (t - 273.15f) / (t - 29.65f)), full = .622f * vapour / max(pressure[k] - .378f * vapour, 1.f);
        l = max(0.f, l + (water[q] - full - l) / (1 + latent / cp * full * 17.67f * 243.5f / ((t - 29.65f) * (t - 29.65f))));
      }
      liquid[q] = l;
      lift[q] = 9.81f * ((heat[q] + latent / (cp * exner[k]) * l - heat0[k]) / heat0[k] + .608f * (water[q] - l - water0[k]) - l);
    }
  });
}

// ---------------------------------------------------------------- Lighting clouds
struct Rng { uint64_t s; float operator()() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return float((s >> 40) * (1.0 / 16777216.0)); } };
struct Volume {
  int nx, ny, nz;
  float dx;
  const float *d;
  inline int cell(float x, int n) const { int i = (int)floorf(x / dx) % n; return i < 0 ? i + n : i; }
  inline float at(float x, float y, float z) const {
    x = x / dx - .5f; y = y / dx - .5f; z = z / dx - .5f;
    if (z <= -1 || z >= nz) return 0;
    float X = floorf(x), Y = floorf(y), Z = floorf(z), a = x - X, b = y - Y;
    int i = (int)X % nx, j = (int)Y % ny, k = (int)Z;
    if (i < 0) i += nx;
    if (j < 0) j += ny;
    int i1 = i + 1 == nx ? 0 : i + 1, j1 = j + 1 == ny ? 0 : j + 1;
    auto level = [&](int k) { if (k < 0 || k >= nz) return 0.f; const float *p = d + size_t(k) * ny * nx; return lerp(lerp(p[size_t(j) * nx + i], p[size_t(j) * nx + i1], a), lerp(p[size_t(j1) * nx + i], p[size_t(j1) * nx + i1], a), b); };
    return lerp(level(k), level(k + 1), z - Z);
  }
};
const int BLOCK = 8;
struct Blocks { // The densest value in each block, to step quickly through clear air.
  int x, y, z;
  vector<float> most;
  Blocks(const Volume &v) : x((v.nx + BLOCK - 1) / BLOCK), y((v.ny + BLOCK - 1) / BLOCK), z((v.nz + BLOCK - 1) / BLOCK), most(size_t(x) * y * z) { add(v); }
  void add(const Volume &v) { for (int k = 0; k < v.nz; k++) for (int j = 0; j < v.ny; j++) for (int i = 0; i < v.nx; i++) { float &m = most[index(i, j, k)]; m = max(m, v.d[(size_t(k) * v.ny + j) * v.nx + i]); } }
  inline size_t index(int i, int j, int k) const { return (size_t(k / BLOCK) * y + j / BLOCK) * x + i / BLOCK; }
  void grow() {
    vector<float> old = most;
    for (int k = 0; k < z; k++) for (int j = 0; j < y; j++) for (int i = 0; i < x; i++) {
      float m = 0;
      for (int c = max(0, k - 1); c <= min(z - 1, k + 1); c++) for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) m = max(m, old[(size_t(c) * y + (j + b + y) % y) * x + (i + a + x) % x]);
      most[(size_t(k) * y + j) * x + i] = m;
    }
  }
};
// Optical depth from each cell towards the sun.
extern "C" void sunward(int nx, int ny, int nz, float dx, const float *ext, const float *sun, float reach, float *depth) {
  Volume v{nx, ny, nz, dx, ext};
  parallel(size_t(nz) * ny, [&](long q) {
    int k = q / ny, j = q % ny;
    for (int i = 0; i < nx; i++) {
      float x = (i + .5f) * dx, y = (j + .5f) * dx, z = (k + .5f) * dx, t = 0, s = dx * .8f, r = s * .5f;
      while (r < reach && t < 60) {
        float up = z + sun[2] * r;
        if (up > nz * dx || up < 0) break;
        t += s * v.at(x + sun[0] * r, y + sun[1] * r, up);
        r += s;
        if (r > dx * 24) s = dx * 1.6f;
      }
      depth[(size_t(k) * ny + j) * nx + i] = t;
    }
  });
}
// Light that has bounced many times, by random walks from coarse cells: from the sun, the sky and the ground.
// Forward scattering is folded into a thinner medium (`thin`) that scatters evenly.
extern "C" void glow(int nx, int ny, int nz, float dx, const float *ext, const float *depth, int cx, int cy, int cz, int paths, float thin, const float *active, int seed, float *out) {
  Volume v{nx, ny, nz, dx, ext}, t{nx, ny, nz, dx, depth};
  Blocks blocks(v);
  float wide = nx * dx / cx, top = nz * dx, block = BLOCK * dx;
  parallel(size_t(cz) * cy, [&](long q) {
    int k = q / cy, j = q % cy;
    Rng r{0x9E3779B97F4A7C15ull * (q + 1) + seed};
    for (int w = 0; w < 8; w++) r();
    for (int i = 0; i < cx; i++) {
      size_t id = (size_t(k) * cy + j) * cx + i;
      float *o = out + 3 * id;
      o[0] = o[1] = o[2] = 0;
      if (active[id] <= 0) continue;
      double sun = 0, sky = 0, ground = 0;
      for (int n = 0; n < paths; n++) {
        float x = (i + r()) * wide, y = (j + r()) * wide, z = (k + r()) * wide;
        for (int bounce = 0; bounce < 140; bounce++) {
          float c = 2 * r() - 1, s = sqrtf(max(0.f, 1 - c * c)), f = 6.2831853f * r(), ux = s * cosf(f), uy = s * sinf(f), far_ = 0;
          bool escaped = false;
          for (;;) {
            if (far_ > 2.5e4f || z < 0 || z >= top) { escaped = true; break; }
            float m = blocks.most[blocks.index(v.cell(x, nx), v.cell(y, ny), min(nz - 1, (int)(z / dx)))] * thin;
            auto leave = [&](float p, float u) { p /= block; return u > 0 ? (floorf(p) + 1 - p) / u : u < 0 ? (floorf(p) - p) / u : 1e9f; };
            float edge = max(1e-3f, min({leave(x, ux), leave(y, uy), leave(z, c)}) * block) + .02f, step = m > 1e-7f ? -logf(1 - r() * .9999999f) / m : 1e9f;
            bool hit = step < edge;
            step = min(step, edge);
            x += ux * step; y += uy * step; z += c * step; far_ += step;
            if (!hit) continue;
            if (z < 0 || z >= top) { escaped = true; break; }
            if (r() * m < ext[(size_t(min(nz - 1, (int)(z / dx))) * ny + v.cell(y, ny)) * nx + v.cell(x, nx)] * thin) break;
          }
          if (escaped) { (c > 0 ? sky : ground) += 1; break; }
          sun += expf(-min(60.f, thin * t.at(x, y, z)));
        }
      }
      o[0] = sun / paths / 12.566371f; o[1] = sky / paths; o[2] = ground / paths;
    }
  });
}
struct Shape {
  float sx, sy, sz;                     // towards the sun
  float detail, carve, soft;            // size of the smallest billows, how deeply they cut, and how soft their edges are
  float warp, warplen, bend, bendlen;   // small and large distortions, which also hide the repeat
  float cover, coverlen, bias;          // broad clearings between groups of cloud
  float forward, back, share, reach, curve, seed, fine, billow, near_, far_;
};
// March each view ray from `start` to `stop`. Gives alpha, mean distance, then direct sun, bounced sun, sky and ground light.
extern "C" void look(long n, const float *dir, const float *eye, const float *pixels, const float *start, const float *stop, int nx, int ny, int nz, float dx, const float *water, const float *smooth,
                     const float *depth, int cx, int cy, int cz, const float *J, const Shape *L, float ext, float *out) {
  Volume v{nx, ny, nz, dx, water}, soft{nx, ny, nz, dx, smooth}, t{nx, ny, nz, dx, depth};
  Blocks blocks(v);
  blocks.add(soft);
  blocks.grow();
  const float wide = nx * dx / cx, top = nz * dx, R = 6.371e6f;
  const uint32_t s0 = (uint32_t)L->seed;
  auto bent = [&](float x, float y, float &X, float &Y, float &cover) {
    float s = 1 / L->bendlen;
    X = x + L->bend * 1.6f * perlin(x * s, y * s, 3.7f, s0 + 1);
    Y = y + L->bend * 1.6f * perlin(x * s, y * s, 9.1f, s0 + 2);
    cover = L->cover <= 0 ? 1.f : lerp(1.f, step(-.32f, .22f, perlin(x / L->coverlen, y / L->coverlen, 1.3f, s0 + 3) * 1.5f + .6f * perlin(x / L->coverlen * 2.3f, y / L->coverlen * 2.3f, 5.3f, s0 + 4) + L->bias), L->cover);
  };
  auto density = [&](float x, float y, float X, float Y, float z, float cover, float px, int detail) -> float {
    float size = L->warplen, amount = L->warp, a = X, b = Y, c = z;
    for (int o = 0; o < (detail > 1 ? 4 : detail ? 2 : 0) && size >= px * 1.6f; o++, size *= .47f, amount *= .52f) {
      a += amount * perlin(x / size, y / size, z / size, s0 + 11 + o * 3);
      b += amount * perlin(x / size, y / size, z / size, s0 + 12 + o * 3);
      c += .8f * amount * perlin(x / size, y / size, z / size, s0 + 13 + o * 3);
    }
    float far_ = step(L->near_, L->far_, hypotf(x - eye[0], y - eye[1])); // distant cloud reads a smoother copy
    float q = far_ <= 0 ? v.at(a, b, c) : far_ >= 1 ? soft.at(a, b, c) : lerp(v.at(a, b, c), soft.at(a, b, c), far_);
    q = q <= .002f ? 0 : q * cover - (1 - cover) * .35f;
    if (q <= 0) return 0;
    if (!detail) return ext * q;
    float e = 0, A = 1, N = 0, f = 1 / L->detail;
    for (int o = 0; o < (detail > 1 ? 4 : 1) && 1 / f >= px * 1.4f; o++, A *= .56f, f *= 2.13f) {
      e += A * lerp(perlin(x * f * 1.3f, y * f * 1.3f, z * f * 1.3f, s0 + 51 + o) * 1.3f + .5f, 1 - cells(x * f, y * f, z * f, s0 + 31 + o), L->billow);
      N += A;
    }
    if (N > 0) { float cut = L->carve * (1 - e / N); q *= step(cut, cut + L->soft, q); }
    return ext * q;
  };
  auto phase = [](float g, float c) { return (1 - g * g) / (12.566371f * powf(1 + g * g - 2 * g * c, 1.5f)); };
  const long CHUNK = 512;
  parallel((n + CHUNK - 1) / CHUNK, [&](long chunk) {
    for (long id = chunk * CHUNK, last = min(n, id + CHUNK); id < last; id++) {
      const float *d = dir + 3 * id, pix = pixels[id], end = min(stop[id], L->reach);
      float *o = out + 6 * id;
      for (int c = 0; c < 6; c++) o[c] = 0;
      if (d[2] <= 1e-4f && eye[2] < 1) continue;
      float cs = d[0] * L->sx + d[1] * L->sy + d[2] * L->sz, ph = lerp(phase(L->back, cs), phase(L->forward, cs), L->share);
      float r = start[id], T = 1, far_ = 0, seen = 0;
      Rng rng{0x9E3779B97F4A7C15ull * (id + 3)};
      rng(); rng();
      const float jitter = .35f + .3f * rng();
      auto height = [&](float r) { return eye[2] + d[2] * r + L->curve * r * r * (1 - d[2] * d[2]) / (2 * R); };
      while (r < end && T > .004f) {
        float z = height(r), px = max(r * pix, L->fine);
        if ((z > top && d[2] >= 0) || (z < 0 && d[2] <= 0)) break;
        if (z < 0 || z > top) { r += max(dx, (z < 0 ? -z : z - top) / max(.02f, fabsf(d[2])) * .98f); continue; }
        float x = eye[0] + d[0] * r, y = eye[1] + d[1] * r, X, Y, cover;
        bent(x, y, X, Y, cover);
        if (blocks.most[blocks.index(v.cell(X, nx), v.cell(Y, ny), min(nz - 1, (int)(z / dx)))] * cover <= .01f) { r += max(dx * BLOCK * .55f, r * .004f); continue; }
        float ds = min(max(dx * .42f, px * 1.1f), dx * 2.f) * (T < .5f ? 1.5f : 1.f), k = density(x, y, X, Y, z, cover, px, 2);
        if (k <= 1e-6f) { r += ds * 1.1f; continue; }
        ds = min({ds, max(dx * .15f, 1.1f / k), end - r + 1e-3f});
        float xs = x + d[0] * ds * jitter, ys = y + d[1] * ds * jitter, zs = z + d[2] * ds * jitter, keep = expf(-k * ds), a = T * (1 - keep);
        // Direct sun: fine steps close by, then the stored depth.
        float od = 0, sr = 0, st = max(px * 1.2f, dx * .18f), ax, ay, az, bx, by, bc;
        for (int i = 0; i < 7 && od < 40; i++, sr += st, st *= 1.55f) {
          float mid = sr + st * .5f;
          ax = xs + L->sx * mid; ay = ys + L->sy * mid; az = zs + L->sz * mid;
          bent(ax, ay, bx, by, bc);
          od += st * density(ax, ay, bx, by, az, bc, max(px, st * .5f), i < 3 ? 2 : 1);
        }
        ax = xs + L->sx * sr; ay = ys + L->sy * sr; az = zs + L->sz * sr;
        bent(ax, ay, bx, by, bc);
        if (az < top && az > 0) od += t.at(bx, by, az) * lerp(.6f, 1.f, bc);
        // Bounced light from the coarse cells around this point.
        bent(xs, ys, bx, by, bc);
        float fx = bx / wide - .5f, fy = by / wide - .5f, fz = min(max(zs / wide - .5f, 0.f), cz - 1.001f), light[3] = {0, 0, 0}, W = 0;
        int i0 = (int)floorf(fx), j0 = (int)floorf(fy), k0 = (int)fz;
        for (int c = 0; c < 2; c++) for (int b = 0; b < 2; b++) for (int e = 0; e < 2; e++) {
          const float *p = J + 3 * ((size_t(k0 + c) * cy + ((j0 + b) % cy + cy) % cy) * cx + ((i0 + e) % cx + cx) % cx);
          float w = (e ? fx - i0 : 1 - fx + i0) * (b ? fy - j0 : 1 - fy + j0) * (c ? fz - k0 : 1 - fz + k0);
          if (p[0] + p[1] + p[2] <= 0) continue;
          W += w;
          for (int s = 0; s < 3; s++) light[s] += w * p[s];
        }
        // The first few forward bounces travel deeper than the unscattered beam.
        float even = .0796f, lobe = .42f * expf(-od * .22f) * lerp(even, lerp(phase(.35f, cs), even, .3f), .8f) + .20f * expf(-od * .055f) * even;
        o[2] += a * (expf(-od) * ph + lobe);
        for (int s = 0; s < 3; s++) o[3 + s] += W > 1e-4f ? a * light[s] / W : 0;
        far_ += a * r; seen += a; T *= keep; r += ds;
      }
      o[0] = 1 - T;
      o[1] = seen > 0 ? far_ / seen : 0;
    }
  });
}

// ---------------------------------------------------------------- Northern lights
struct Curtain { float turn, away, sway, length, phase, width, low, tall, bright, seed; }; // kilometres
// Light from thin folded sheets between 90 and 330 km up. Rays rise together because they are sampled along the sheet.
// `out` holds the green of the lower sheet, the violet above it, and a soft glow around both.
extern "C" void aurora(long n, const float *dir, int count, const Curtain *sheets, int steps, float *out) {
  const float R = 6371.f, low = 88, high = 330;
  parallel((n + 255) / 256, [&](long chunk) {
    for (long id = chunk * 256, last = min(n, id + 256); id < last; id++) {
      const float *d = dir + 3 * id;
      float *o = out + 3 * id;
      o[0] = o[1] = o[2] = 0;
      if (d[2] < .01f) continue;
      auto along = [&](float h) { return -R * d[2] + sqrtf(R * R * d[2] * d[2] + 2 * R * h + h * h); };
      float r0 = along(low), r1 = along(high), ds = (r1 - r0) / steps, jitter = .25f + .5f * unit(mix((int)id, 1, 2, 9));
      for (int i = 0; i < steps; i++) {
        float r = r0 + (i + jitter) * ds, x = d[0] * r, y = d[1] * r, z = sqrtf(max(0.f, R * R + 2 * R * d[2] * r + r * r)) - R;
        for (int c = 0; c < count; c++) {
          const Curtain &s = sheets[c];
          uint32_t seed = (uint32_t)s.seed;
          float u = x * cosf(s.turn) + y * sinf(s.turn), w = -x * sinf(s.turn) + y * cosf(s.turn) - s.away;
          float L = s.length, fold = s.sway * (sinf(u / L * 6.2832f + s.phase) + 1.1f * perlin(u / (L * .55f), 2.3f, 0, seed) + .5f * perlin(u / (L * .19f), w / (L * .5f), 0, seed + 1));
          float across = w - fold + 5 * perlin(u / 21, w / 40, z / 160, seed + 2);
          float sheet = expf(-across * across / (s.width * s.width)) + .10f * expf(-fabsf(across) / (s.width * 5));
          if (sheet < .004f) continue;
          float rays = .55f + .75f * perlin(u / 9.5f, 1.7f, z / 900, seed + 3) + .55f * perlin(u / 3.1f, 4.1f, z / 700, seed + 4), patch = step(-.42f, .35f, perlin(u / (L * .8f), 7.7f, 0, seed + 5));
          float base = s.low + 7 * perlin(u / 34, 9.1f, 0, seed + 6), up = z - base;
          if (up < -14) continue;
          float power = sheet * max(.05f, rays) * lerp(.18f, 1.f, patch) * s.bright * ds, tall = s.tall * (.7f + .6f * max(0.f, rays));
          o[0] += power * step(-9, 8, up) * expf(-max(0.f, up) / tall);
          o[1] += power * .55f * step(tall * .5f, tall * 2.2f, up) * expf(-up / (tall * 2.1f));
          o[2] += .16f * expf(-fabsf(across) / (s.width * 7)) * lerp(.18f, 1.f, patch) * s.bright * ds * step(-14, 20, up) * expf(-max(0.f, up) / (tall * 1.6f));
        }
      }
    }
  });
}
