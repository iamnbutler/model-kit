"""Small woodwork: bevelled boards with the building sheet's grain, and nail heads."""

import numpy as np
from mesh import Mesh, V, X, Y, Z, rgb, tint, unit
from PIL import Image
from town_finish import TownSheet

PLAIN = (233.0, 232.0)


def fibres(p, n, along, density=300, seed=0.0):
    """Texture coordinates with the grain running along a direction. density is pixels per metre."""
    along = unit(along - n * (along @ n)) if abs(along @ n) < 0.98 else unit(np.cross(n, X if abs(n[0]) < 0.9 else Y))
    a, b = p @ along, p @ np.cross(n, along)
    w, h = min(246, np.ptp(a) * density), min(40, np.ptp(b) * density)
    s = (abs(p.sum()) * 17.3 + seed) % 1
    return np.column_stack(
        (
            4 + (a - a.min()) / max(np.ptp(a), 1e-9) * w + s * (246 - w),
            163.5 + (b - b.min()) / max(np.ptp(b), 1e-9) * h + (1 - s) * (40 - h),
        )
    )


def plank(m, at, size, tone, *, R=None, bevel=0.004, density=300, end=1.14, edge=1.1):
    """A board with softened long edges. The grain follows its longest side."""
    size = np.array(size, float)
    order = np.argsort(-size, kind="stable")
    length, wide, thick = size[order]
    b = min(bevel, thick * 0.32)
    part = Mesh()
    part.box((0, 0, 0), (wide, length, thick), tone, b=b)
    A = np.zeros((3, 3))
    for local, axis in zip((1, 0, 2), order):
        A[axis, local] = 1
    if np.linalg.det(A) < 0:
        A[:, 2] *= -1
    for p, c, uv, _, n, _ in part.faces:
        # End grain is paler, and the worn bevels catch the light.
        flat = abs(n[1]) > 0.9
        c[:] = tint(tone, end if flat else edge if 0.1 < abs(n[0]) < 0.99 else 1)
        uv[:] = PLAIN if flat else fibres(p, n, Y, density, length * 7)
    m.put(part, V(*at), A if R is None else R @ A)
    return m


def nail(m, at, axis, r=0.005, tone="4a4550"):
    part = Mesh()
    part.lathe(V(0, 0, 0), [(r, 0), (r * 0.82, r * 0.36), (0.0, r * 0.52)], 7, tone, axis=unit(axis), caps=False)
    for f in part.faces:
        f[2][:] = PLAIN
    m.put(part, V(*at))
    return m


class Beside:
    """Two sheets side by side, so stone and timber can share one material."""

    def __init__(self, left, right):
        self.left, self.right = left.image().convert("RGB"), right.image().convert("RGB")
        self.offset = self.left.width

    def image(self):
        im = Image.new("RGB", (self.offset + self.right.width, max(self.left.height, self.right.height)), "white")
        im.paste(self.left, (0, 0))
        im.paste(self.right, (self.offset, 0))
        return im.quantize(240, dither=Image.Dither.NONE)

    def shift(self, m):
        """Move a mesh painted with the right-hand sheet onto the pair."""
        for f in m.faces:
            f[2][:, 0] += self.offset
        return m


def plain(m):
    """Point faces without texture coordinates at the sheet's plain swatch."""
    for f in m.faces:
        if (f[2] == 6).all():
            f[2][:] = PLAIN
            # The swatch is a pale grey. Lift the tone to match.
            f[1][:] = np.clip(rgb(f[1]) * (255 / 232), 0, 255)
    return m


__all__ = ["Beside", "PLAIN", "TownSheet", "fibres", "nail", "plain", "plank", "Z"]
