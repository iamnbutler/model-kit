"""Smooth simple shapes for the tavern's patrons.

Lengths are in metres, with the guest seated at the origin and facing +Z. A patron
is a few big shapes. Each one keeps a pose for every mood, made of the same joints,
so the game can blend from one to the other as patience drains.
"""

from io import BytesIO

import numpy as np
from handpaint import V, X, Y, Z, cos, ease, lay, noise, pi, rgb, shade, sin, spin, tau
from inn_motion import thin, turns
from inn_paint import Painted, tint
from inn_table import SEAT, TABLE
from revolving import accessor, join, split
from scipy.spatial import cKDTree
from softform import catmull

# The front of the chair's back, the near edge of the table and the near rim of a plate.
CHAIR, EDGE, RIM = -0.224, 0.30, 0.31
# Points round a large shape, so that no facet shows at four times the hall's size.
ROUND = 40


class Patron(Painted):
    """A guest with a pose for each mood, shapes that its parts can melt into, and limbs that bend without a seam."""

    def __init__(self, sheet=(512, 512), **kw):
        super().__init__(sheet, **kw)
        self.moods, self.melts, self.then, self.fades, self.bends, self.kept = {}, {}, {}, {}, {}, None
        # A JPEG leaves faint blocks and lines on pale smooth cloth, where a PNG does not.
        self.exact = False

    def arrays(self):
        self.kept = self.kept or super().arrays()
        return self.kept

    def image_bytes(self):
        """A JPEG, because a palette would leave steps in the soft shading."""
        out = BytesIO()
        if self.exact:
            self.pixels.save(out, "PNG", optimize=True)
            return "image/png", out.getvalue()
        self.pixels.save(out, "JPEG", quality=92, subsampling=0, optimize=True)
        return "image/jpeg", out.getvalue()

    def both(self, now, then, paint, *, melt, **kw):
        """A surface, and the places its points move to as the part melts."""
        self.then[self.grid(now, paint, **kw)] = melt, np.asarray(then, float) @ self.M.T + self.T

    def glb(self, name, mood="happy"):
        """The guest at rest in one of its moods, with its clips."""
        pose = dict(self.moods[mood])
        weights = pose.pop("melt", {})
        self.rest, melts = pose, {k: dict(v) for k, v in self.melts.items()}
        for part, melt in dict.fromkeys((q.joint, melt) for q, (melt, _) in self.then.items()):
            # Whatever else belongs to the part stays where it is.
            pairs = [(q.W, self.then[q][1] if self.then.get(q, (None,))[0] == melt else q.W) for q in self.patches if q.joint == part]
            melts.setdefault(self.joints[part][0], {})[melt] = carried(pairs)
        pivots = {name: at for name, at, _ in self.joints}
        return skinned(melted(super().glb(name), melts, weights, pivots, self.fades), self.bends, pivots)


def coat(tone, seed=0, brush=0.05, *, along=(1, 0.1, 1), dry=0.030, pale=None, deep=None, high=None, low=None):
    """One colour in matte paint: faint broad patches and fine dry strokes.

    along is the stretch of the strokes on each axis, or a function that lays points out along them.
    pale(s) and deep(s) say, from 0 to 1, where an edge is lighter and where a hollow is darker. high and low are colours for the two.
    """
    light, dark = rgb(high) if high else lay(tint(tone, 0.36), "fff0cf", 0.26), rgb(low) if low else lay(tint(tone, -0.42), "3a1f4a", 0.22)

    def paint(s):
        fine = noise(along(s.w) if callable(along) else s.w * along, 62, seed + 40, 2)
        c = shade(s.fill(tone), brush * noise(s.w, (5, 9, 5), seed, 2) + dry * fine)
        c = lay(c, dark, deep(s) * (1 + 0.25 * fine)) if deep else c
        return lay(c, light, pale(s) * (1 + 0.35 * fine)) if pale else c

    return paint


def power(v, e):
    return np.sign(v) * np.abs(v) ** e


# Round shapes


def ring(w, d, square=1.0, n=ROUND):
    """Half a width and depth as a closed ring of (x, z) points: an ellipse at 1, nearer a box as square falls."""
    a = np.linspace(0, tau, n + 1)
    p = np.column_stack((w * power(np.sin(a), square), d * power(np.cos(a), square)))
    p[-1] = p[0]
    return p


def loop(w, d, y, square=1.0, z=0.0, n=ROUND):
    """A ring as points at one height."""
    p = ring(w, d, square, n)
    return np.column_stack((p[:, 0], np.full(len(p), y), p[:, 1] + z))


def skin(m, rows, paint, *, inside=False, n=ROUND, **kw):
    """Loft rings from the bottom up. A row is (half width, half depth, height, square, middle z)."""
    return m.grid(np.array([loop(*r, n=n) for r in rows]), paint, flip=inside, **kw)


def closed(m, rows, paint, split=0.5, *, thinner=False, n=ROUND, **kw):
    """Loft rings that close at the top. The part that faces up is painted as seen from above, so no seam meets at the crown.

    thinner leaves out every other point of that part, where the rings are small and close together.
    """
    i = max(1, min(len(rows) - 2, round(len(rows) * split)))
    P = np.array([loop(*r, n=n) for r in rows])
    if thinner:
        few = P[i:, ::2].copy()
        # The ring they share keeps to the coarser one, so no gap opens between them.
        P[i, 1::2] = (P[i, :-1:2] + P[i, 2::2]) / 2
    m.grid(P[: i + 1], paint, **kw)
    m.grid(few if thinner else P[i:], paint, **{**kw, "planar": True})


def dome(w, d, y, high, square=1.0, z=0.0, *, full=0.8, rows=10, top=1.0):
    """Rows of a dome that starts upright and closes at its top. full below 1 is plumper than a ball."""
    out = []
    for q in np.linspace(0, pi / 2, rows + 1):
        k = max(cos(q), 0.0) ** full if q < pi / 2 - 1e-9 else 0.0
        out.append((w * k, d * k, y + high * sin(q) ** full, square + (top - square) * (q / (pi / 2)) ** 1.5, z))
    return out


def ball(m, at, r, paint, *, flat=(1, 1, 1), n=24, R=None, **kw):
    """A ball, or an egg when flat gives three scales."""
    t = np.linspace(0, pi, n // 2 + 1)
    prof = np.column_stack((r * np.sin(t), -r * np.cos(t)))
    prof[[0, -1], 0] = 0
    with m.at(at, R, flat):
        m.lathe(prof, n, paint, **kw)


def rings(points, size, rows, n=20, side=Z, square=1.0):
    """Rings along a smooth curve, as a grid. size(k) is half a width along side and half a thickness across it."""
    p, far = course(points, 24)
    at = lambda k: V(*(np.interp(k * far[-1], far, p[:, i]) for i in range(3)))  # noqa: E731
    a, out = np.linspace(0, tau, n + 1), []
    for k in rows:
        x, y, _ = frame(at(min(1, k + 0.012)) - at(max(0, k - 0.012)), side(k) if callable(side) else side).T
        w, t = size(k)
        out.append(at(k) + np.outer(w * power(np.cos(a), square), x) + np.outer(t * power(np.sin(a), square), y))
    P = np.array(out)
    P[:, -1] = P[:, 0]
    return P


def rounded(k, start, blunt=2.0):
    """How the last part of a curve narrows to its end: 1 up to start, then round to 0."""
    return (1 - np.clip((k - start) / (1 - start), 0, 1) ** blunt) ** 0.5


# Limbs in links


class Limb:
    """The joints of a limb, where each one turns, and the way each link points at rest."""

    def __init__(self, names, pivots, side):
        self.names, self.pivots, self.side = names, np.array(pivots), side


def course(points, steps=16):
    """A dense smooth line through the points, and the distance along it."""
    p = catmull([V(*q) for q in points], steps) if len(points) > 2 else np.array([V(*q) for q in points], float)
    return p, np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]


def frame(way, side):
    z = way / np.linalg.norm(way)
    x = np.asarray(side, float) - z * (z @ side)
    x /= np.linalg.norm(x)
    return np.column_stack((x, np.cross(z, x), z))


def limb(m, name, points, links, wide, thick, paint, *, side=X, n=16, rows=4, square=1.0, tip=1.0, blunt=1.0, inner=None, last=None):
    """A soft limb along a curve, cut into links with round ends that overlap, so it can bend without a gap.

    wide(k) and thick(k) are half sizes at k from 0 to 1 along it. side is the way its width runs, or
    a function of k. tip is how far the end reaches beside its thickness, and it stays thicker as blunt falls.
    last(m, middle, axes) adds something to the last link.
    """
    p, far = course(points)
    long = far[-1]
    at = lambda k: V(*(np.interp(k * long, far, p[:, i]) for i in range(3)))  # noqa: E731
    sides = side if callable(side) else (lambda k: side)
    a = np.linspace(0, tau, n + 1)

    def axes(k):
        e = 0.5 / len(p)
        return frame(at(min(1, k + e)) - at(max(0, k - e)), sides(k))

    def row(k, shift=0.0, w=1.0, t=1.0):
        x, y, z = axes(k).T
        return at(k) + z * shift + np.outer(wide(k) * w * power(np.cos(a), square), x) + np.outer(thick(k) * t * power(np.sin(a), square), y)

    names, pivots = [f"{name} {i + 1}" for i in range(links)], [at(i / links) for i in range(links)] + [at(1)]

    def link(i):
        k0, k1 = i / links, (i + 1) / links
        with m.joint(names[i], pivots[i]):
            # A round end behind the pivot fills the bend.
            P = [row(k0, -thick(k0) * sin(q), 1 - 0.5 * (1 - cos(q)) if q < pi / 2 - 1e-6 else 0.0, max(cos(q), 0) if q < pi / 2 - 1e-6 else 0.0) for q in (pi / 2, pi / 3, pi / 6)]
            P += [row(k) for k in np.linspace(k0, k1, rows + 1)]
            if i == links - 1:
                P += [row(1, tip * thick(1) * sin(q), max(cos(q), 0) ** 0.8 if q < pi / 2 - 1e-6 else 0.0, max(cos(q), 0) ** blunt if q < pi / 2 - 1e-6 else 0.0) for q in (pi / 8, pi / 4, 3 * pi / 8, pi / 2)]
            P = np.array(P)
            P[:, -1] = P[:, 0]
            m.grid(P, paint, crease=80)
            if inner:
                inner(i)
            if i == links - 1 and last:
                last(m, at(1), axes(1))
            if i + 1 < links:
                link(i + 1)

    link(0)
    return Limb(names, pivots, [sides((i + 0.5) / links) for i in range(links)])


def chain(m, name, at, long, links, wide, thick, paint, *, n=14, square=1.0, tip=2.0, end=6, last=None):
    """A soft strap made straight ahead over many short joints, in one skin, so that it can lie along any curve.

    wide(k) and thick(k) are half sizes at k from 0 to 1 along it. tip is how far its round end reaches beside its thickness.
    last(m, middle) adds something to the last joint.
    """
    at, a, step = V(*at), np.linspace(0, tau, n + 1), long / links

    def ring(z, w, t):
        P = at + np.column_stack((w * power(np.cos(a), square), t * power(np.sin(a), square), np.full(n + 1, z)))
        P[-1] = P[0]
        return P

    ks = np.arange(2 * links + 1) / (2 * links)
    round_ = pi / 2 * np.arange(1, end + 1) / end
    rows = [ring(0, 0, 0), *(ring(k * long, wide(k), thick(k)) for k in ks), *(ring(long + tip * thick(1) * sin(q), wide(1) * max(cos(q), 0) ** 0.8, thick(1) * max(cos(q), 0)) for q in round_)]
    names, pivots = [f"{name} {i + 1}" for i in range(links)], [at + i * step * Z for i in range(links + 1)]

    def hold(p):
        """The middle of a link follows its own joint, and from there to the next one the hold passes over evenly."""
        k = np.clip((p[:, 2] - at[2]) / step - 0.5, 0, links - 1)
        return np.maximum(1 - np.abs(k[:, None] - np.arange(links)), 0)

    def link(i):
        with m.joint(names[i], pivots[i]):
            if i == 0:
                m.bends[names[0]] = name, names, hold
                m.grid(np.array(rows), paint, crease=80)
            if i + 1 < links:
                link(i + 1)
            elif last:
                last(m, at + long * Z)

    link(0)
    return Limb(names, pivots, [X] * links)


def follow(arm, points, up=Y):
    """Turns that lay a limb along another curve, keeping the length of every link.

    It twists as little as it can on the way, and its end lies flat unless it climbs.
    """
    p, far = course(points, 24)
    # The curve goes straight on at its end, for a limb that is longer.
    p = np.vstack((p, p[-1] + (p[-1] - p[-2]) / (far[-1] - far[-2]) * np.linspace(0.05, 2, 40)[:, None]))
    here, i, ways, sides = p[0], 0, [], []
    for a, b in zip(arm.pivots, arm.pivots[1:]):
        long = np.linalg.norm(b - a)
        while np.linalg.norm(p[i] - here) < long:
            i += 1
        way = p[i] - here
        ways.append(way / np.linalg.norm(way))
        here = here + long * ways[-1]
    was, side = ways[0], arm.side[0]
    for way in ways:
        # The smallest turn from one link to the next carries the side along.
        axis = np.cross(was, way)
        side = side + np.cross(axis, side) + np.cross(axis, np.cross(axis, side)) / (1 + max(was @ way, -0.9))
        side = side - way * (way @ side)
        was, side = way, side / np.linalg.norm(side)
        sides.append(side)
    flat = np.cross(up, ways[-1])
    flat = flat if sides[-1] @ flat >= 0 else -flat
    roll = np.arctan2(np.cross(sides[-1], flat) @ ways[-1], sides[-1] @ flat) * (flat @ flat)
    out, turn = {}, np.eye(3)
    for j, (name, way, side) in enumerate(zip(arm.names, ways, sides)):
        q = roll * (j + 1) / len(ways)
        side = cos(q) * side + sin(q) * np.cross(way, side)
        R = frame(way, side) @ frame(arm.pivots[j + 1] - arm.pivots[j], arm.side[j]).T
        out[name] = {"rotation": turns([turn.T @ R])[0]}
        turn = R
    out[arm.names[0]]["translation"] = p[0] - arm.pivots[0]
    return out


# Bending


def skinned(data, bends, pivots):
    """Share some meshes between joints, so that they bend. bends is {node: (name of its mesh, joints, how much of each point every joint holds)}."""
    if not bends:
        return data
    g, b = split(data)
    b += b"\0" * (-len(b) % 4)

    def add(values, kind, code, **kw):
        g["bufferViews"].append(dict(buffer=0, byteOffset=len(b), byteLength=values.nbytes, **kw))
        b.extend(values.tobytes())
        g["accessors"].append(dict(bufferView=len(g["bufferViews"]) - 1, componentType=code, type=kind, count=len(values)))
        return len(g["accessors"]) - 1

    ids = {node["name"]: i for i, node in enumerate(g["nodes"])}
    for part, (name, joints, hold) in bends.items():
        k, new = g["nodes"][ids[part]].pop("mesh"), len(g["nodes"])
        if part not in joints:
            # Nothing hangs from a part that only holds a mesh, so the part itself moves out to the root.
            new = ids[part]
            next(node for node in g["nodes"] if new in node.get("children", ()))["children"].remove(new)
        g["meshes"][k]["name"] = name
        for prim in g["meshes"][k]["primitives"]:
            a = g["accessors"][prim["attributes"]["POSITION"]]
            p = np.frombuffer(bytes(b), "<f4", a["count"] * 3, g["bufferViews"][a["bufferView"]]["byteOffset"]).reshape(-1, 3)
            share = np.pad(hold(p + pivots[part]), ((0, 0), (0, max(0, 4 - len(joints)))))
            most = np.argsort(-share, axis=1, kind="stable")[:, :4]
            share = np.take_along_axis(share, most, 1)
            share /= share.sum(1, keepdims=True)
            prim["attributes"] |= dict(JOINTS_0=add(np.where(share > 0, most, 0).astype("u1"), "VEC4", 5121, target=34962), WEIGHTS_0=add(share.astype("<f4"), "VEC4", 5126, target=34962))
        # What takes a point of the mesh to its place beside each joint at rest.
        back = np.repeat(np.eye(4)[None], len(joints), 0)
        back[:, 3, :3] = [pivots[part] - pivots[q] for q in joints]
        g.setdefault("skins", []).append(dict(name=name, joints=[ids[q] for q in joints], inverseBindMatrices=add(back.reshape(-1, 16).astype("<f4"), "MAT4", 5126)))
        g["scenes"][0]["nodes"].append(new)
        g["nodes"][new : new + 1] = [dict(name=name, mesh=k, skin=len(g["skins"]) - 1)]
        for clip in g.get("animations", ()):
            for channel in clip["channels"]:
                # The mesh takes its melting with it.
                if channel["target"] == dict(node=ids[part], path="weights"):
                    channel["target"]["node"] = new
    return join(g, b)


# Melting


def smooth_normals(at, p, faces):
    """Normals of a moved surface, shared by every corner that started in the same place and faced the same way."""
    g = np.cross(p[faces[:, 1]] - p[faces[:, 0]], p[faces[:, 2]] - p[faces[:, 0]])
    _, same = np.unique(np.round(at, 4), axis=0, return_inverse=True)
    same = same.ravel()
    n = np.zeros((same.max() + 1, 3))
    for k in range(3):
        np.add.at(n, same[faces[:, k]], g)
    size = np.linalg.norm(n, axis=1)
    flat = size < 1e-12
    if flat.any():
        # A point whose faces have all closed up looks the way its nearest neighbour does.
        where = np.zeros((len(n), 3))
        where[same] = p
        n[flat] = n[~flat][cKDTree(where[~flat]).query(where[flat])[1]]
        size = np.linalg.norm(n, axis=1)
    return (n / size[:, None])[same]


def carried(pairs):
    """A melt that takes every point of some surfaces to its place in others with the same layout."""
    now, then = (np.vstack([q[i].reshape(-1, 3) for q in pairs]) for i in (0, 1))
    tree = cKDTree(now)

    def move(p):
        far, i = tree.query(p)
        assert far.max() < 2e-5, f"a point lies {far.max():.5f} m off its surface"
        return then[i]

    return move


def melted(data, melts, weights, pivots, fades):
    """Add morph targets. melts is {node: {shape: function of points in the room}}, pivots says where each node stands at rest,
    weights says how far each shape has set in, and fades is {clip: {shape: [(time, how far)]}}."""
    if not melts:
        return data
    g, b = split(data)
    b += b"\0" * (-len(b) % 4)

    def read(k, dim):
        a = g["accessors"][k]
        v = g["bufferViews"][a["bufferView"]]
        kind = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
        return np.frombuffer(b, dtype=kind, count=a["count"] * dim, offset=v.get("byteOffset", 0)).reshape(-1, dim)

    for i, node in enumerate(g["nodes"]):
        if node["name"] not in melts or "mesh" not in node:
            continue
        base, mesh, shapes = pivots[node["name"]], g["meshes"][node["mesh"]], melts[node["name"]]
        for prim in mesh["primitives"]:
            p, n = (read(prim["attributes"][k], 3).astype(float) for k in ("POSITION", "NORMAL"))
            f = read(prim["indices"], 1).reshape(-1, 3).astype(int)
            prim["targets"] = []
            for move in shapes.values():
                q = move(p + base) - base
                m = smooth_normals(p, q, f)
                item = {}
                for key, v, kw in (("POSITION", q - p, dict(min=(q - p).astype("f").min(0).tolist(), max=(q - p).astype("f").max(0).tolist())), ("NORMAL", m - n, {})):
                    item[key] = accessor(g, b, v, "VEC3", **kw)
                    g["bufferViews"][g["accessors"][item[key]]["bufferView"]]["target"] = 34962
                prim["targets"].append(item)
        mesh["weights"] = [float(weights.get(k, 0)) for k in shapes]
        mesh["extras"] = {"targetNames": list(shapes)}
        for clip in g.get("animations", ()):
            rows = fades.get(clip["name"], {})
            if not any(k in rows for k in shapes):
                continue
            t = np.array([k[0] for k in next(iter(rows.values()))])
            keys = np.array(thin(t, np.column_stack([[k[1] for k in rows[s]] if s in rows else 0 * t for s in shapes]), "scale"))
            at, out = accessor(g, b, keys[:, 0], "SCALAR", min=[float(t[0])], max=[float(t[-1])]), accessor(g, b, keys[:, 1:].ravel(), "SCALAR")
            clip["channels"].append(dict(sampler=len(clip["samplers"]), target=dict(node=i, path="weights")))
            clip["samplers"].append(dict(input=at, output=out, interpolation="LINEAR"))
    return join(g, b)


__all__ = ["CHAIR", "EDGE", "RIM", "ROUND", "SEAT", "TABLE", "Limb", "Patron", "V", "X", "Y", "Z", "ball", "chain", "closed", "coat", "course", "dome", "ease", "follow", "frame", "limb", "power", "ring", "rings", "rounded", "skin", "spin", "tint"]
