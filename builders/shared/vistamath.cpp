// Terrain, mist and palettes for the backdrops. Called from vistamath.py.
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <functional>
#include <queue>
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
enum Kind { FBM, RIDGE, BILLOW, CELL, ID, CRACK, PUFF };
static float noise(float x, float y, float z, int octaves, float lac, float gain, uint32_t s, int kind) {
  float other;
  if (kind == ID) { cells(x, y, z, s, &other); return other; }
  if (kind == CRACK) { float a = cells(x, y, z, s, nullptr, &other); return other - a; }
  float a = 1, t = 0, n = 0, carry = 1;
  for (int o = 0; o < octaves; o++) {
    float v = kind == CELL ? cells(x, y, z, s + o * 131) : kind == PUFF ? 1 - cells(x, y, z, s + o * 131) : perlin(x, y, z, s + o * 131) * 1.45f;
    if (kind == RIDGE) { v = 1 - fabsf(v); v *= v; v *= carry; carry = sat(v * 1.6f); }
    if (kind == BILLOW) v = fabsf(v) * 2 - .6f;
    t += a * v; n += a; a *= gain;
    x = x * lac + 17.13f; y = y * lac - 9.71f; z = z * lac + 4.37f;
  }
  return kind == RIDGE || kind == CELL || kind == PUFF ? t / n : t;
}
extern "C" void field(long n, const float *x, const float *y, const float *z, int octaves, float lac, float gain, int seed, int kind, float *out) {
  const long B = 8192;
  parallel((n + B - 1) / B, [&](long q) {
    for (long i = q * B, e = min(n, i + B); i < e; i++) out[i] = noise(x[i], y[i], z ? z[i] : 0.f, octaves, lac, gain, seed, kind);
  });
}

// Rivers cut rising rock. Braun and Willett's implicit stream power step, with cells jittered off the grid.
extern "C" void erode(int nx, int ny, float dx, float *h, const float *up, const float *K, const float *talus, const uint8_t *base,
                      int iters, float dt, float m, float kd, int seed, float *area) {
  size_t n = size_t(nx) * ny;
  static const int DX[8] = {1, 1, 0, -1, -1, -1, 0, 1}, DY[8] = {0, 1, 1, 1, 0, -1, -1, -1};
  vector<int> order(n), outlet(n);
  vector<float> length(n), old(n);
  vector<uint8_t> seen(n);
  typedef pair<float, int> Cell;
  for (int it = 0; it < iters; it++) {
    // Fill closed hollows from the edge inwards. This also orders every cell after its outlet.
    fill(seen.begin(), seen.end(), 0);
    priority_queue<Cell, vector<Cell>, greater<Cell>> open;
    vector<int> pit;
    size_t count = 0, head = 0;
    for (size_t p = 0; p < n; p++) if (base[p]) { seen[p] = 1; open.push({h[p], (int)p}); }
    while (!open.empty() || head < pit.size()) {
      int p;
      if (head < pit.size() && (open.empty() || h[pit[head]] <= open.top().first)) p = pit[head++];
      else { p = open.top().second; open.pop(); }
      if (head == pit.size()) { pit.clear(); head = 0; }
      order[count++] = p;
      int i = p % nx, j = p / nx;
      for (int d = 0; d < 8; d++) {
        int a = i + DX[d], b = j + DY[d];
        if (a < 0 || b < 0 || a >= nx || b >= ny) continue;
        int k = b * nx + a;
        if (seen[k]) continue;
        seen[k] = 1;
        if (h[k] <= h[p]) { h[k] = h[p] + 1e-4f * dx; pit.push_back(k); } else open.push({h[k], k});
      }
    }
    parallel(ny, [&](long j) {
      for (int i = 0; i < nx; i++) {
        int p = j * nx + i;
        outlet[p] = p; length[p] = dx;
        if (base[p]) continue;
        float best = 0;
        for (int d = 0; d < 8; d++) {
          int a = i + DX[d], b = j + DY[d];
          if (a < 0 || b < 0 || a >= nx || b >= ny) continue;
          int k = b * nx + a;
          float jx = .9f * (unit(mix(a, b, 1, seed)) - unit(mix(i, j, 1, seed))), jy = .9f * (unit(mix(a, b, 2, seed)) - unit(mix(i, j, 2, seed)));
          float L = dx * max(.35f, hypotf(DX[d] + jx, DY[d] + jy)), s = (h[p] - h[k]) / L;
          if (s <= 0) continue;
          s *= .7f + .6f * unit(mix(i * 8 + d, j, it, seed));
          if (s > best) { best = s; outlet[p] = k; length[p] = L; }
        }
      }
    });
    for (size_t i = 0; i < n; i++) area[i] = dx * dx;
    for (size_t k = count; k-- > 0;) { int p = order[k]; if (outlet[p] != p) area[outlet[p]] += area[p]; }
    for (size_t k = 0; k < count; k++) {
      int p = order[k], r = outlet[p];
      if (base[p]) continue;
      float v = h[p] + dt * up[p];
      if (r != p) {
        float F = K[p] * dt * powf(area[p], m) / length[p], limit = h[r] + talus[p] * length[p];
        v = (v + F * h[r]) / (1 + F);
        if (v > limit) v = lerp(v, limit, .85f);
      }
      h[p] = v;
    }
    if (kd > 0) {
      copy(h, h + n, old.begin());
      float s = min(.2f, kd * dt / (dx * dx));
      parallel(ny, [&](long j) {
        for (int i = 0; i < nx; i++) {
          int p = j * nx + i;
          if (base[p]) continue;
          float around = old[max(i - 1, 0) + j * nx] + old[min(i + 1, nx - 1) + j * nx] + old[i + max(j - 1, 0L) * nx] + old[i + min(j + 1, ny - 1L) * nx];
          h[p] += s * (around - 4 * old[p]);
        }
      });
    }
  }
}

static inline float cubic(float a, float b, float c, float d, float t) { return b + .5f * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))); }

// Bicubic or bilinear lookup in grid coordinates. Points outside take the nearest edge.
extern "C" void sample(int nx, int ny, const float *h, long n, const float *x, const float *y, float *out, int linear) {
  const long B = 8192;
  auto at = [&](int i, int j) { return h[size_t(min(max(j, 0), ny - 1)) * nx + min(max(i, 0), nx - 1)]; };
  parallel((n + B - 1) / B, [&](long q) {
    for (long k = q * B, e = min(n, k + B); k < e; k++) {
      float X = floorf(x[k]), Y = floorf(y[k]), u = x[k] - X, v = y[k] - Y;
      int i = X, j = Y;
      if (linear) { out[k] = lerp(lerp(at(i, j), at(i + 1, j), u), lerp(at(i, j + 1), at(i + 1, j + 1), u), v); continue; }
      float r[4];
      for (int d = 0; d < 4; d++) r[d] = cubic(at(i - 1, j - 1 + d), at(i, j - 1 + d), at(i + 1, j - 1 + d), at(i + 2, j - 1 + d), u);
      out[k] = cubic(r[0], r[1], r[2], r[3], v);
    }
  });
}

// Lowest height that still sees the sun over each cell.
extern "C" void sunlid(int nx, int ny, float dx, const float *h, float sx, float sy, float rise, float reach, float *out) {
  parallel(ny, [&](long j) {
    for (int i = 0; i < nx; i++) {
      float lid = -1e9f, s = dx;
      for (float d = 0; d < reach; d += s) {
        float x = i + sx * d / dx, y = j + sy * d / dx;
        if (x < 0 || y < 0 || x > nx - 1 || y > ny - 1) break;
        int a = x, b = y, a1 = min(a + 1, nx - 1), b1 = min(b + 1, ny - 1);
        float u = x - a, v = y - b;
        lid = max(lid, lerp(lerp(h[size_t(b) * nx + a], h[size_t(b) * nx + a1], u), lerp(h[size_t(b1) * nx + a], h[size_t(b1) * nx + a1], u), v) - d * rise);
        s = dx * (1 + d / (40 * dx));
      }
      out[size_t(j) * nx + i] = lid;
    }
  });
}

struct Mist {
  float haze, scale;                          // extinction per metre at the datum, and its scale height
  float level, thick, dens, cell, warp, lift; // valley mist: top, softness, extinction, size of the drifts, turbulence, how far it follows the ground
  float hx, hy, hz;                           // towards the sun
  float g, ambient, near_, seed, sharp, patch, drift;
  float level2, thick2, dens2, from2, cell2;  // a second bank beyond from2
};
// Light added and lost between the eye and each pixel. Shadows of the hills fall through the mist.
extern "C" void air(long n, const float *dir, const float *dist, const float *eye, int nx, int ny, float dx, float ox, float oy, const float *h, const float *lid,
                    const Mist *m, int steps, const float *sun, const float *sky, const float *zenith, float *T, float *S) {
  static const float beta[3] = {.72f, .95f, 1.42f}; // clear air scatters more blue than red
  const long B = 2048;
  const uint32_t seed = (uint32_t)m->seed;
  parallel((n + B - 1) / B, [&](long q) {
    for (long k = q * B, e = min(n, k + B); k < e; k++) {
      const float *d = dir + 3 * k;
      float cs = d[0] * m->hx + d[1] * m->hy + d[2] * m->hz, g = m->g;
      float forward = (1 - g * g) / powf(1 + g * g - 2 * g * cs, 1.5f), phase = .72f * forward + .28f * .75f * (1 + cs * cs);
      float t[3] = {1, 1, 1}, s[3] = {0, 0, 0}, r0 = 0, ratio = powf(max(dist[k], m->near_ * 1.001f) / m->near_, 1.f / steps);
      for (int i = 0; i < steps; i++) {
        float r1 = m->near_ * powf(ratio, i + 1), r = .5f * (r0 + r1), ds = r1 - r0;
        r0 = r1;
        float x = eye[0] + d[0] * r, y = eye[1] + d[1] * r, z = eye[2] + d[2] * r;
        float gx = min(max((x - ox) / dx, 0.f), nx - 1.001f), gy = min(max((y - oy) / dx, 0.f), ny - 1.001f);
        int a = gx, b = gy;
        float u = gx - a, v = gy - b;
        size_t p = size_t(b) * nx + a;
        float ground = lerp(lerp(h[p], h[p + 1], u), lerp(h[p + nx], h[p + nx + 1], u), v), shade = lerp(lerp(lid[p], lid[p + 1], u), lerp(lid[p + nx], lid[p + nx + 1], u), v);
        float lit = step(-6.f - .004f * r, 10.f + .012f * r, z - shade), haze = m->haze * expf(-max(z, 0.f) / m->scale), fog = 0;
        if (m->dens > 0) {
          float c = m->cell, w = noise(x / c * .6f, y / c * .6f, z / c * 1.2f, 3, 2.1f, .5f, seed + 9, FBM) * m->warp;
          float fine = noise(x / c + w + m->drift, y / c + w * .7f, z / c * 2.1f - w, 5, 2.17f, .52f, seed, FBM), big = noise(x / (c * 4.3f), y / (c * 4.3f), 0, 2, 2, .5f, seed + 77, FBM);
          float top = m->level + m->thick * (1.1f * fine + m->patch * big) + m->lift * ground;
          fog = m->dens * step(m->thick * .55f, -m->thick * .8f, z - top) * lerp(1.f, step(-.35f * m->sharp, .45f, fine + .55f * big + .35f * step(m->thick, -m->thick, z - top)), m->sharp);
        }
        if (m->dens2 > 0 && r > m->from2 * .82f) {
          float c = m->cell2, fine = noise(x / c, y / c, z / c * 2.2f, 4, 2.1f, .5f, seed + 301, FBM), big = noise(x / (c * 4), y / (c * 4), 0, 2, 2, .5f, seed + 377, FBM);
          float top = m->level2 + m->thick2 * (1.1f * fine + 1.1f * big);
          fog += m->dens2 * step(m->from2 * .82f, m->from2 * 1.12f, r) * step(m->thick2 * .7f, -m->thick2 * .9f, z - top) * lerp(1.f, step(-.4f, .4f, fine + .5f * big), .55f);
        }
        for (int c = 0; c < 3; c++) {
          float ext = haze * beta[c] + fog, keep = expf(-ext * ds), ambient = lerp(sky[c], zenith[c], .35f) * m->ambient;
          float source = (haze * beta[c] * (sun[c] * lit * phase + ambient) + fog * (sun[c] * lit * (.55f * forward + .6f) + ambient * 1.05f)) / max(ext, 1e-9f);
          s[c] += t[c] * (1 - keep) * source;
          t[c] *= keep;
        }
        if (t[1] < .004f) break;
      }
      for (int c = 0; c < 3; c++) { T[3 * k + c] = t[c]; S[3 * k + c] = s[c]; }
    }
  });
}

// Floyd-Steinberg in RGBA against a palette in the same space. Opaque pixels only take opaque entries.
extern "C" void diffuse(int w, int h, const float *px, const uint8_t *solid, int n, const float *palette, const uint8_t *opaque, float amount, uint8_t *out) {
  vector<float> rows(size_t(w + 2) * 8, 0.f);
  float *a = rows.data(), *b = a + size_t(w + 2) * 4;
  for (int y = 0; y < h; y++) {
    fill(b, b + size_t(w + 2) * 4, 0.f);
    bool back = y & 1;
    int s = back ? -1 : 1;
    for (int k = 0; k < w; k++) {
      int x = back ? w - 1 - k : k, id = 0;
      size_t p = size_t(y) * w + x;
      if (!solid[p]) { out[p] = 0; continue; }
      const float *q = px + 4 * p;
      float c[4], best = 1e30f;
      for (int i = 0; i < 4; i++) c[i] = q[i] + a[(x + 1) * 4 + i];
      for (int j = 0; j < n; j++) {
        if (q[3] > 228.f && !opaque[j]) continue;
        float d = 0;
        for (int i = 0; i < 4; i++) { float t = c[i] - palette[4 * j + i]; d += t * t * (i == 1 ? 1.6f : 1.f); }
        if (d < best) { best = d; id = j; }
      }
      out[p] = id + 1;
      for (int i = 0; i < 4; i++) {
        float d = max(-40.f, min(40.f, (c[i] - palette[4 * id + i]) * amount));
        a[(x + 1 + s) * 4 + i] += d * 7 / 16; b[(x + 1 - s) * 4 + i] += d * 3 / 16; b[(x + 1) * 4 + i] += d * 5 / 16; b[(x + 1 + s) * 4 + i] += d / 16;
      }
    }
    swap(a, b);
  }
}
