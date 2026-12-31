"""Write clips for the tavern guests as poses sampled over one loop.

A pose maps a joint to {"t": shift, "r": turn, "s": scale} from its rest. Shifts are in
drawing units and a turn is (yaw, pitch, roll) in degrees or a matrix. A hand may give
{"at": point, "turn": matrix} instead, in metres in the room, and stays there whatever the
body does. Every clip keys every joint that any clip moves, so one clip can follow another
without leaving a paw behind.
"""

from handpaint import V, cos, ease, np, pi, sin, spin, tau, unit
from scipy.spatial.transform import Rotation, Slerp

CHANNELS = (("translation", "t", (0.0, 0.0, 0.0)), ("rotation", "r", (0.0, 0.0, 0.0)), ("scale", "s", (1.0, 1.0, 1.0)))
# The largest error, in drawing units or as part of a quaternion, that dropping a key may cause.
SLACK = {"translation": 0.0005, "rotation": 0.0014, "scale": 0.002}


def matrix(turn):
    return turn if np.shape(turn) == (3, 3) else spin(*turn)


def aim(along, arm):
    """The turn of a hand whose cutlery points along one way while its wrist leads another."""
    z = unit(V(*along))
    y = unit(V(*arm) - z * (z @ V(*arm)))
    return np.column_stack((np.cross(y, z), y, z))


def beat(t, *keys):
    """A value eased from one (time, value) key to the next."""
    at = [k[0] for k in keys]
    i = int(np.clip(np.searchsorted(at, t, "right") - 1, 0, len(at) - 2))
    a, b = (np.asarray(keys[j][1], float) for j in (i, i + 1))
    return a + (b - a) * float(ease(at[i], at[i + 1], t))


def swing(a, b, k):
    """Turn part of the way from one matrix to another."""
    return Slerp((0, 1), Rotation.from_matrix([a, b]))(float(np.clip(k, 0, 1))).as_matrix()


def thud(t, start, long=0.36, high=1.0):
    """Lift slowly and drop fast, landing at the end."""
    u = (t - start) / long
    return high * float(ease(0, 0.62, u) * (1 - ease(0.66, 1, u) ** 1.6)) if 0 < u < 1 else 0.0


def shut(t, *moments, half=0.075):
    """1 while the eyes are closed in a blink."""
    return max([0.0, *(1 - abs(t - b) / half for b in moments if abs(t - b) < half)])


class Rig:
    def __init__(self, m):
        self.m, self.size, self.acts = m, m.size, []
        self.pivot = {name: at for name, at, _ in m.joints}
        self.parent = {name: m.joints[p][0] if p else None for name, _, p in m.joints[1:]}
        self.shape = {name: np.vstack([q.W.reshape(-1, 3) for q in m.patches if q.joint == i] or [np.zeros((1, 3))]) - at for i, (name, at, _) in enumerate(m.joints)}

    def frame(self, pose, joint):
        """Matrix and origin of a joint in the room, in metres."""
        if joint is None:
            return np.eye(3), V(0, 0, 0)
        M, o = self.frame(pose, self.parent[joint])
        base = self.pivot[self.parent[joint]] if self.parent[joint] else V(0, 0, 0)
        p = pose.get(joint, {})
        return M @ matrix(p.get("r", (0, 0, 0))) * np.asarray(p.get("s", (1, 1, 1)), float), o + M @ (self.pivot[joint] - base + V(*p.get("t", (0, 0, 0)))) * self.size

    def point(self, pose, joint, at):
        """Where a point of the drawing ends up in the room."""
        M, o = self.frame(pose, joint)
        return o + M @ (V(*at) - self.pivot[joint]) * self.size

    def resting(self, hand, x, z, top, turn):
        """Middle of a hand that just touches a level surface."""
        return V(x, top - self.size * (self.shape[hand] @ turn.T)[:, 1].min(), z)

    def settle(self, pose):
        """Replace points in the room with shifts and turns from the parent."""
        out = {}
        for joint, p in pose.items():
            if "at" in p:
                M, o = self.frame(pose, self.parent[joint])
                inside = np.linalg.inv(M)
                p = {"t": inside @ (V(*p["at"]) - o) / self.size - (self.pivot[joint] - self.pivot[self.parent[joint]]), "r": Rotation.from_matrix(inside @ p["turn"]).as_matrix() if "turn" in p else (0, 0, 0)}
            out[joint] = p
        return out

    def add(self, name, period, rate, pose, loop=True):
        """rate is keys per second. pose(t) runs from 0 to the period, and a loop ends on its first pose."""
        n = max(2, round(period * rate))
        self.acts.append((name, period, [self.settle(pose(period * (i % n if loop else i) / n)) for i in range(n + 1)], pose))

    def write(self, only=None):
        moving = {(j, path) for _, _, rows, _ in self.acts for r in rows for j, p in r.items() for path, k, _ in CHANNELS if k in p}
        order = {name: i for i, (name, *_) in enumerate(self.m.joints)}
        for name, period, rows, _ in self.acts:
            if only and name not in only:
                continue
            tracks, times = {}, np.linspace(0, period, len(rows))
            for joint, path in sorted(moving, key=lambda q: (order[q[0]], q[1])):
                k, still = next((k, d) for p, k, d in CHANNELS if p == path)
                tracks.setdefault(joint, {})[path] = thin(times, [r.get(joint, {}).get(k, still) for r in rows], path)
            self.m.clip(name, tracks)

    def stand(self, name, t):
        """Rest the piece in one moment of a clip."""
        pose = self.settle(next(a[3] for a in self.acts if a[0] == name)(t))
        self.m.rest = {j: {path: turns([p[k]])[0] if path == "rotation" else p[k] for path, k, _ in CHANNELS if k in p} for j, p in pose.items()}


def turns(rows):
    return Rotation.from_matrix([matrix(r) for r in rows]).as_euler("YXZ", degrees=True)


def thin(times, rows, path):
    """Drop keys that the straight line between their neighbours already gives."""
    v = np.array([np.asarray(r, float) for r in rows]) if path != "rotation" else Rotation.from_matrix([matrix(r) for r in rows]).as_quat()
    if path == "rotation":
        for i in range(1, len(v)):
            v[i] *= 1 if v[i] @ v[i - 1] >= 0 else -1
    keep, a = [0], 0
    while a < len(v) - 1:
        b = a + 1
        while b + 1 < len(v):
            k = ((times[a : b + 2] - times[a]) / (times[b + 1] - times[a]))[:, None]
            if np.abs(v[a] + (v[b + 1] - v[a]) * k - v[a : b + 2]).max() > SLACK[path]:
                break
            b += 1
        keep.append(b)
        a = b
    out = turns(rows) if path == "rotation" else v
    return [(float(times[i]), *map(float, out[i])) for i in keep]


def stroll(q, stride=0.12, lift=0.055):
    """Both feet at one phase of a walk, at the crew's pace."""
    foot = lambda f: {"t": (0, lift * max(0, sin(q + f)), -stride * cos(q + f)), "r": (0, -15.6 * sin(q + f + 0.5), 0)}  # noqa: E731
    return {"Foot L": foot(0), "Foot R": foot(pi)}


__all__ = ["Rig", "aim", "beat", "cos", "ease", "pi", "shut", "sin", "spin", "stroll", "swing", "tau", "thud"]
