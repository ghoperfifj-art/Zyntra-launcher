"""A small painter for pixel art: shapes are formulas over the pixels, shaded with a short ramp of tones."""
import numpy as np
from PIL import Image

R2 = 2 ** 0.5


def ramp(text):
    """'1a0b02 5a2c08 ...' from the darkest (the outline) to the glint."""
    return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in text.split()], float)


class Canvas:
    """x to the right, y down; for diagonal things u runs from the handle's end to the tip, v to its upper left."""

    def __init__(s, w=32, h=None):
        h = h or w
        s.w, s.h = w, h
        s.rgb, s.a = np.zeros((h, w, 3)), np.zeros((h, w))
        s.line = np.zeros((h, w, 3))
        s.y, s.x = np.mgrid[0:h, 0:w].astype(float)
        s.u, s.v = ((s.x - 3) + (h - 4 - s.y)) / R2, ((h - 4 - s.y) - (s.x - 3)) / R2

    def paint(s, mask, tone, ramp_, outline=True, alpha=1.0):
        """tone 0..1 picks from the ramp's second colour to its last; the first is the outline."""
        n = len(ramp_) - 1
        t = np.broadcast_to(np.asarray(tone, float), mask.shape)
        i = np.clip((t * n).astype(int), 0, n - 1) + 1
        s.rgb[mask], s.a[mask] = ramp_[i][mask], alpha
        s.line[mask] = ramp_[0] if outline else -1

    def dot(s, x, y, colour):
        if 0 <= x < s.w and 0 <= y < s.h:
            s.rgb[int(y), int(x)], s.a[int(y), int(x)], s.line[int(y), int(x)] = colour, 1, -1

    def outline(s):
        """A line of each part's own darkest colour around it."""
        solid, src, a = s.a > 0, s.line.copy(), s.a.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in range(s.h):
                for x in range(s.w):
                    yy, xx = y + dy, x + dx
                    if not solid[y, x] and a[y, x] == 0 and 0 <= yy < s.h and 0 <= xx < s.w and solid[yy, xx] and src[yy, xx, 0] >= 0:
                        s.rgb[y, x], a[y, x] = src[yy, xx], 1
        s.a = a
        return s

    def image(s):
        return Image.fromarray(np.dstack([s.rgb, s.a * 255]).clip(0, 255).astype(np.uint8), "RGBA")


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def poly(x, y, points):
    """Whether each pixel's middle is inside the polygon."""
    inside = np.zeros(x.shape, bool)
    n = len(points)
    for i in range(n):
        (x1, y1), (x2, y2) = points[i], points[(i + 1) % n]
        if y1 == y2:
            continue
        cross = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
        inside ^= cross
    return inside


def edge(mask):
    """Pixels of the mask that touch its outside from the upper left (lit) and from the lower right (dark)."""
    pad = np.pad(mask, 1)
    up, left, down, right = pad[:-2, 1:-1], pad[1:-1, :-2], pad[2:, 1:-1], pad[1:-1, 2:]
    return mask & (~up | ~left), mask & (~down | ~right)


def bevel(mask, base=0.5, lit=0.35, dark=0.3):
    hi, lo = edge(mask)
    return base + lit * hi - dark * (lo & ~hi)
