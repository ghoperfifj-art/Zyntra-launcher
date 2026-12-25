"""The five beasts: their bodies as boxes on bones, their skins, and every pose they are drawn in."""
import math
import zlib

import numpy as np
from PIL import Image

from draw import ramp
from model import Model

SIZE, FIT = 256, 0.7
WALK = 8  # pictures in one round of the walk
POSES = [("idle", 0.0)] + [("walk", i / WALK) for i in range(WALK)] + [("sit", 0.0), ("bite", 0.35), ("bite", 1.0), ("dig", 0.0), ("dig", 1.0)]


# ------------------------------------------------------------------ skins
def seeded(name, face=""):
    return np.random.default_rng(zlib.crc32(f"{name}/{face}".encode()))


def noise(w, h, rng, cell=3.0):
    """Soft spots, 0..1."""
    gw, gh = max(2, int(w / cell) + 2), max(2, int(h / cell) + 2)
    g = rng.random((gh, gw))
    y, x = np.mgrid[0:h, 0:w]
    fx, fy = x / max(w - 1, 1) * (gw - 1.001), y / max(h - 1, 1) * (gh - 1.001)
    x0, y0 = fx.astype(int), fy.astype(int)
    tx, ty = fx - x0, fy - y0
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    return (g[y0, x0] * (1 - tx) + g[y0, x0 + 1] * tx) * (1 - ty) + (g[y0 + 1, x0] * (1 - tx) + g[y0 + 1, x0 + 1] * tx) * ty


def toned(tone, r, alpha=None):
    n = len(r)
    i = np.clip((np.asarray(tone) * n).astype(int), 0, n - 1)
    out = np.zeros((*i.shape, 4))
    out[..., :3] = r[i]
    out[..., 3] = 255 if alpha is None else np.where(alpha, 255, 0)
    return out


SIDE = {"up": 0.14, "down": -0.2, "north": 0.02, "south": -0.02, "west": 0.0, "east": 0.0}


def fur(r, stripes=0.0, cracks=None, tip=None):
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        t = 0.5 + SIDE[face] + 0.26 * (noise(w, h, rng, 4) - 0.5)
        off, run = rng.integers(0, 7, w), rng.integers(3, 6, w)  # tufts of hair
        t = t + np.where((y + off[x]) % run[x] == 0, -0.13, 0) + np.where((y + off[x]) % run[x] == 1, 0.08, 0)
        if face not in ("up", "down"):
            t = t + 0.1 - 0.24 * (y / max(h - 1, 1))
        if stripes:
            t = t - stripes * (np.sin(x * 0.55 + 2.2 * np.sin(y * 0.35 + rng.random() * 6)) > 0.55)
        out = toned(t.clip(0.02, 0.97), r)
        if tip is not None and h > 4 and face not in ("up", "down"):
            m = y > h - 2.5 - 1.6 * (off[x] % 2)
            out[m, :3] = tip[2]
        if cracks is not None:
            n = np.abs(noise(w, h, rng, 5) - 0.5)
            out[(n < 0.035) & (rng.random((h, w)) < 0.9), :3] = cracks[3]
            out[(n >= 0.035) & (n < 0.075), :3] = cracks[1]
        return out
    return paint


def tiger(r, dark):
    """Short bright hair with dark stripes from the back down the sides."""
    base = fur(r)

    def paint(face, w, h, name):
        out = base(face, w, h, name)
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        across, down = (y, x) if face in ("up", "down") else (x, y)
        n, deep = (h, w) if face in ("up", "down") else (w, h)
        if n < 9 or face == "down":
            return out
        for k in range(max(1, n // 7)):
            c = (k + 0.5) * n / max(1, n // 7) + rng.integers(-1, 2)
            reach = deep if face == "up" else deep * (0.42 + 0.25 * rng.random())
            half = 1.5 if face == "up" else 1.7 * (1 - down / max(reach, 1))
            m = (np.abs(across - c - 1.2 * np.sin(down * 0.5 + k)) < half) & (down < reach)
            if face == "up":
                m &= np.abs(down - deep / 2) > deep * 0.14
            out[m, :3] = dark[(rng.integers(0, 3, m.sum()))]
        return out
    return paint


def stone(r, moss=None, veins=None, cell=5.0):
    def paint(face, w, h, name):
        rng = seeded(name, face)
        n = max(3, int(w * h / cell / cell))
        px, py, pt = rng.random(n) * w, rng.random(n) * h, rng.random(n)
        y, x = np.mgrid[0:h, 0:w] + 0.5
        d = np.hypot(x[..., None] - px, y[..., None] - py)
        near = np.argsort(d, axis=2)[..., :2]
        d1, d2 = np.take_along_axis(d, near, 2)[..., 0], np.take_along_axis(d, near, 2)[..., 1]
        who = near[..., 0]
        t = 0.42 + SIDE[face] + 0.3 * (pt[who] - 0.5) + 0.12 * ((x - px[who]) + (y - py[who]) < -1) + 0.1 * (rng.random((h, w)) - 0.5)
        t = np.where(d2 - d1 < 0.7, t - 0.26, t)
        t[0, :] += 0.1
        out = toned(t.clip(0.02, 0.97), r)
        if veins is not None:
            m = (d2 - d1 < 0.8) & (noise(w, h, rng, 6) > 0.52)
            out[m, :3] = veins[2 + (rng.integers(0, 2, m.sum()))]
        if moss is not None and face != "down":
            m = noise(w, h, rng, 4) > (0.5 if face == "up" else 0.62 + 0.4 * y / h)
            out[m, :3] = moss[(1 + 2.9 * rng.random((h, w))[m]).astype(int)]
        return out
    return paint


def crystal(r):
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        k = rng.random() * 0.2
        t = 0.55 + k + SIDE[face] - 0.35 * (x / max(w - 1, 1)) + 0.25 * (1 - y / max(h - 1, 1)) - 0.12
        t = t + 0.2 * (((x + y) // 3) % 3 == 0)
        if w > 2:
            t[:, 0] += 0.25; t[:, -1] -= 0.18
        t[0, :] += 0.2
        return toned(t.clip(0.12, 0.99), r)
    return paint


def flame(r):
    """Tongues of fire: the picture is cut out along their edge."""
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        p = seeded(name).random() * 6
        if face == "up":
            y = h - 1 - y
        c = x / max(w - 1, 1) * 2 - 1
        top = 0.94 * np.clip(1 - np.abs(c) ** 1.7 * 0.62, 0, 1) - 0.27 * (0.5 + 0.5 * np.sin(x * 1.9 + p)) - 0.14 * (0.5 + 0.5 * np.sin(x * 0.8 + 2 * p))
        up = 1 - (y + 0.5) / h
        depth = (top - up) / np.maximum(top, 0.05)
        t = 0.12 + 1.0 * depth - 0.3 * np.abs(c) + 0.1 * (rng.random((h, w)) - 0.5)
        return toned(t.clip(0.02, 0.97), r, depth > 0)
    return paint


def fringe(r):
    """Hair that hangs in locks, cut out below."""
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        low = h * (0.55 + 0.45 * np.abs(np.sin(x * 0.75 + rng.random() * 6))) - rng.integers(0, 2, w)[x]
        t = 0.62 - 0.35 * (y / h) + 0.14 * (np.sin(x * 1.9) > 0.3) + 0.08 * (rng.random((h, w)) - 0.5)
        return toned(t.clip(0.02, 0.97), r, y < low)
    return paint


def bark(r, moss=None, glow=None):
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        t = 0.46 + SIDE[face] + 0.2 * np.sin(x * 1.5 + 1.3 * np.sin(y * 0.4 + rng.random() * 6)) + 0.16 * (rng.random((h, w)) - 0.5)
        t = np.where(np.sin(x * 1.5 + 1.3 * np.sin(y * 0.4)) < -0.86, 0.08, t)
        out = toned(t.clip(0.02, 0.97), r)
        if glow is not None and h > 5 and w > 3:
            m = np.abs(x - w * 0.5 - 1.6 * np.sin(y * 0.6 + rng.random() * 6)) < 0.6
            out[m & (rng.random((h, w)) < 0.85), :3] = glow[3]
        if moss is not None and face != "down":
            m = noise(w, h, rng, 4) > (0.38 if face == "up" else 0.5 + 0.55 * y / h)
            out[m, :3] = moss[(1 + 3 * rng.random((h, w))[m]).astype(int)]
        return out
    return paint


def leaves(r, flowers=None, holes=0.24):
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        n = noise(w, h, rng, 2.6)
        t = 0.2 + 0.62 * n + SIDE[face] + 0.18 * ((x + 2 * y) % 5 == 0)
        e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
        out = toned(t.clip(0.02, 0.97), r, (n > holes) | (e > 1.5) & (n > holes * 0.4))
        if flowers is not None and w > 4 and h > 4:
            for _ in range(max(1, w * h // 90)):
                i, j = rng.integers(1, w - 1), rng.integers(1, h - 1)
                f = flowers[rng.integers(2, len(flowers))]
                for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= j + b < h and 0 <= i + a < w:
                        out[j + b, i + a, :3] = f if (a, b) != (0, 0) else (255, 232, 120)
                        out[j + b, i + a, 3] = 255
        return out
    return paint


def scales(r, line=None):
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        row = y // 3
        px, py = (x + np.where(row % 2 == 0, 0, 2)) % 4, y % 3
        cell = np.array([[0.2, 0.78, 0.7, 0.2], [0.34, 0.56, 0.5, 0.3], [0.66, 0.2, 0.2, 0.66]])
        t = 0.16 + 0.68 * cell[py, px] + SIDE[face] + 0.2 * (noise(w, h, rng, 6) - 0.5)
        if face not in ("up", "down"):
            t = t - 0.12 * y / max(h - 1, 1)
        out = toned(t.clip(0.02, 0.97), r)
        if line is not None and w > 5 and h > 3:
            m = np.abs((y - h * 0.45) - 1.5 * np.sign(np.sin(x * 0.9 + rng.random() * 3))) < 0.6
            out[m, :3] = line[3]
        return out
    return paint


def membrane(r, bone, glow):
    """A wing's skin: dark, with bright veins, cut in bows below."""
    def paint(face, w, h, name):
        rng = seeded(name, "both")
        y, x = np.mgrid[0:h, 0:w]
        if face in ("south", "east"):
            x = w - 1 - x
        bow = h - 1 - 0.28 * h * np.abs(np.sin(x / max(w - 1, 1) * math.pi * 2.0))
        t = 0.62 - 0.4 * y / h + 0.1 * (rng.random((h, w)) - 0.5)
        out = toned(t.clip(0.05, 0.95), r, y <= bow)
        for k in (0.0, 0.5, 1.0):
            m = np.abs(x - (w - 1) * k - (y * 0.12) * (0.5 - k) * 2) < 0.8
            out[m & (y <= bow), :3] = bone[3]
        m = np.abs(y - h * 0.4 - 2.2 * np.sign(np.sin(x * 0.7 + rng.random())) * (np.sin(x * 1.4) > 0)) < 0.6
        out[m & (y <= bow - 1), :3] = glow[3]
        return out
    return paint


def horn(r):
    def paint(face, w, h, name):
        y, x = np.mgrid[0:h, 0:w]
        t = 0.72 + SIDE[face] - 0.3 * x / max(w, 1) - 0.12 * (y % 3 == 0) - 0.1 * (y / max(h, 1))
        return toned(t.clip(0.05, 0.97), r)
    return paint


def eye(r):
    def paint(face, w, h, name):
        y, x = np.mgrid[0:h, 0:w]
        out = toned(np.full((h, w), 0.72), r)
        out[(y == 0), :3] = r[3]
        if w > 2 and h > 1:
            out[np.abs(x - (w - 1) / 2) < 0.6, :3] = r[0]
        return out
    return paint


def plain(r, base=0.5):
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        t = base + SIDE[face] + 0.16 * (rng.random((h, w)) - 0.5)
        t[0, :] += 0.12
        return toned(t.clip(0.02, 0.97), r)
    return paint


def metal(r, gem=None):
    """Armour of the grown beasts: bright rims, rivets, a gem on the big plates."""
    def paint(face, w, h, name):
        y, x = np.mgrid[0:h, 0:w]
        e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
        t = 0.5 + SIDE[face] + 0.12 * (x + y < (w + h) * 0.4)
        t = np.where(e == 0, np.where((x == 0) | (y == 0), 0.92, 0.2), np.where(e == 1, t - 0.16, t))
        out = toned(t.clip(0.02, 0.97), r)
        if w > 7 and h > 5:
            for i, j in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
                out[j, i, :3] = r[-1]
            if gem is not None:
                m = np.abs(x - (w - 1) / 2) + np.abs(y - (h - 1) / 2) < min(w, h) * 0.26
                out[m, :3] = gem[2]
                out[m & (x + y < (w + h) / 2 - 1.5), :3] = gem[4]
        return out
    return paint


BONE = ramp("4a3a2e 8a7660 c2b091 e8dcbc fffbe8")
LEAF = ramp("16330f 27591b 3f8429 63ad3a 93d655")
FIRE = ramp("8a1206 d63a0c ff7a18 ffb52e ffe573 fffbd6")
ICE = ramp("2a6fae 4fa8dc 8ad8f6 c4f2ff f4fdff")
STEEL = ramp("23272f 444c59 6f7b8c a2afc0 d7e0ea ffffff")
GOLD = ramp("4c2a06 8f560c d08f1c f7c53a ffe98a fffbdc")


SKINS = {
    "stonemaw": {"hide": fur(ramp("1d1a1c 322c2e 4a4144 655a5c 857879")), "shell": stone(ramp("23262b 3a3f47 565d67 767e89 9aa2ac c0c7cf"), LEAF), "rock": stone(ramp("1c1e22 2f3339 484e56 666d76 8a919a"), None, ramp("0d6b6a 14a59c 38e6cf a0fff0")),
                 "gem": crystal(ramp("0a4f58 12939a 2bd9cf 7dfbe6 e6fffa")), "ruby": crystal(ramp("5a0820 a81237 ee2f55 ff7d8f ffe0e2")), "amber": crystal(ramp("6b3206 c26a0c ffa726 ffd473 fff5d0")),
                 "horn": horn(BONE), "eye": eye(ramp("0b3b3d 0fd6c4 8dffee e8fffb ffffff")), "nose": plain(ramp("5b2f33 8d4a4d bb6d6c dd9790"))},
    "firemane": {"hide": fur(ramp("140b0c 241314 3a1d1b 552a22 7a3d2a"), 0, FIRE), "belly": fur(ramp("3a1510 6b2613 a3421a d06a27 f09a45")), "fire": flame(FIRE), "horn": horn(ramp("2a0d08 6b1d0c c1440f ff8c2a ffd27a")),
                 "eye": eye(ramp("6b1500 ffb300 ffe04a fff8b8 ffffff")), "nose": plain(ramp("0b0606 1b0f0f 33201d 553a33")), "claw": horn(ramp("5a1a08 c2430e ff8b24 ffc766 fff0c0"))},
    "frostfang": {"hide": tiger(ramp("7f9dbf a9c3dc cfe0ef e8f2fa f8fcff ffffff"), ramp("24405f 35618c 5b8fbe")), "belly": fur(ramp("a9c3dc cfe0ef e8f2fa f8fcff ffffff")), "fringe": fringe(ramp("7f9ab8 a5bfd8 cadfee e9f4fb ffffff")), "ice": crystal(ICE),
                  "horn": horn(ICE), "eye": eye(ramp("04325e 0fa0ff 7fdcff e4faff ffffff")), "nose": plain(ramp("16202e 27374c 41597a 6885ab")), "claw": horn(ramp("1d2c3f 3a5270 6486a8 9dbcd6"))},
    "woodward": {"bark": bark(ramp("22140a 3a2412 57381d 78512c 9c7143 bf955f")), "mossy": bark(ramp("22140a 3a2412 57381d 78512c 9c7143 bf955f"), LEAF), "rune": bark(ramp("22140a 3a2412 57381d 78512c 9c7143"), None, ramp("2b7a0f 4fc41c 8dff3e d6ff9e")),
                 "leaf": leaves(LEAF), "bloom": leaves(LEAF, ramp("d9417e ff7eb0 ffc2dc fff2b0 ffffff")), "mask": plain(ramp("7d6848 a88f66 cdb78b e8d8b2 fbf3da"), 0.66), "horn": horn(ramp("3a2412 5f4022 87613a b08a5a d8b98a")),
                 "eye": eye(ramp("0f4a08 6dff2a c1ff8a f4ffe4 ffffff")), "cap": plain(ramp("7a0f12 b81d1f e64236 ff8264")), "stem": plain(ramp("b8a88a d8cbb0 f2e9d5 fffdf2"), 0.7), "hoof": plain(ramp("120c08 241811 3b2a1e 57412f"))},
    "stormwing": {"scale": scales(ramp("0c1430 16245a 21398c 3157c4 4f82ec 8db8ff")), "belly": scales(ramp("5e6f99 8397c2 acbfe2 d0ddf4 eef4ff")), "bolt": crystal(ramp("a86a00 ffc21a ffe04a fff4a0 ffffff")), "vein": scales(ramp("0c1430 16245a 21398c 3157c4 4f82ec"), ramp("c98a00 ffcf2a ffe86a fff7b8")),
                  "wing": membrane(ramp("101a46 1b2c74 2b48a8 456fdc 6f9cff"), ramp("0c1430 21398c 4f82ec 8db8ff"), ramp("c98a00 ffcf2a ffe86a fff7b8")), "horn": horn(ramp("7a5200 c98f0c ffcf2a fff0a0 fffbe0")),
                  "eye": eye(ramp("5a3c00 ffe14a fff4a8 ffffff ffffff")), "claw": horn(ramp("0a0f22 1c2748 3b4d80 7086bd"))},
}
for skins in SKINS.values():
    skins.update(steel=metal(STEEL, ramp("0a4f58 12939a 2bd9cf 7dfbe6 e6fffa")), gold=metal(GOLD, ramp("5a0820 a81237 ee2f55 ff7d8f ffe0e2")), strap=plain(ramp("2a170c 4a2b17 6d4425 93643a")))


# ------------------------------------------------------------------ bodies
def swing(t, off, most):
    """The angle of a leg and how much its lower half is lifted, at time t of the walk."""
    a = 2 * math.pi * (t + off)
    return most * math.sin(a), max(0.0, math.cos(a))


def legs(pose, t, most=30):
    """(angle, lift) for front left, front right, back left, back right."""
    if pose == "walk":
        return swing(t, 0, most), swing(t, .5, most), swing(t, .55, most), swing(t, .05, most)
    if pose == "dig":
        return (-52 if t < .5 else 26, .4), (26 if t < .5 else -52, .4), (6, 0), (6, 0)
    if pose == "bite":
        return (-12 * t, 0), (-12 * t, 0), (12 * t, 0), (12 * t, 0)
    return ((0, 0),) * 4


def stonemaw(m, pose, t):
    """Камнеед: a low, broad digger under a shell of rock with crystals growing out of it."""
    (fl, u1), (fr, u2), (bl, u3), (br, u4) = legs(pose, t, 26)
    bob = 0.35 * math.sin(4 * math.pi * t) if pose == "walk" else 0
    sit, dig, bite = pose == "sit", pose == "dig", t if pose == "bite" else 0
    for side, a, b in ((0, fl, u1), (1, fr, u2)):
        x = lambda v: v if side == 0 else 16 - v
        n = "lr"[side]
        with m.bone((a, "x", (8, 7, 3.4)), shift=(0, b * 0.8, 0)):
            m.box(f"arm_{n}", (x(1.4), 2, 1.2), (x(6), 8, 6), "hide"); m.box(f"cuff_{n}", (x(1), 1.6, 0.6), (x(6.4), 4, 6.4), "rock"); m.box(f"paw_{n}", (x(.8), 0, -.6), (x(6.6), 2.2, 5.8), "hide")
            for i in range(3):
                m.box(f"claw{i}_{n}", (x(1.1 + i * 1.9), 0, -3.6), (x(2.4 + i * 1.9), 1.7, 0.2), "horn", (8, "x", (0, .8, 0)))
    for side, a, b in ((0, bl, u3), (1, br, u4)):
        x = lambda v: v if side == 0 else 16 - v
        n = "lr"[side]
        with m.bone((a if not sit else -70, "x", (8, 6.5, 15)), shift=(0, b * 0.8, 0) if not sit else (0, -2.6, -1)):
            m.box(f"leg_{n}", (x(1.6), 1.6, 12.6), (x(6), 8, 17.4), "hide"); m.box(f"foot_{n}", (x(1.2), 0, 11), (x(6.2), 2, 17), "rock")
            for i in range(3):
                m.box(f"toe{i}_{n}", (x(1.5 + i * 1.7), 0, 9.6), (x(2.6 + i * 1.7), 1.2, 11.4), "horn")
    tilt = [(15, "x", (8, 5, 16))] if sit else [(-7, "x", (8, 5, 16))] if dig else []
    with m.bone(*tilt, shift=(0, bob - (2 if sit else 0), 0)):
        m.box("body", (2, 4.4, 0.6), (14, 12.4, 17.6), "hide")
        # the shell: three rows of plates, each lying over the next
        for i, (z, y, w) in enumerate(((-1.4, 12.2, 5.4), (4.6, 13.2, 6.4), (10.8, 12.4, 5.8))):
            with m.bone((-7, "x", (8, y, z + 7))):
                m.box(f"shell{i}", (8 - w + 1, y, z), (8 + w - 1, y + 2, z + 7.6), "shell")
                m.mirror(f"side{i}", (8 - w - 3.4, y - .5, z + .4), (8 - w + 1.6, y + 1.6, z + 7.4), "shell", (44, "z", (8 - w + 1.4, y + 1.2, 0)))
                m.mirror(f"skirt{i}", (8 - w - 2.6, y - 7.4, z + .9), (8 - w - .8, y - 2, z + 6.8), "rock", (-6, "z", (8 - w - 2, y - 2, 0)))
        # crystals
        grown = (("gem", 6.4, 13.4, 1.4, 2.6, 6.4, -14, 8), ("gem", 9.2, 13.4, 2.4, 1.8, 4.2, 10, -16), ("ruby", 4.6, 13, 3.6, 1.6, 3.6, 4, 30), ("amber", 8, 14.6, 7.6, 2.8, 7.2, -8, -10), ("amber", 5.4, 14.4, 8.6, 1.8, 4.6, -14, 24), ("gem", 10.8, 14, 8, 2, 5, 6, -30),
                 ("ruby", 7.4, 13.6, 13.6, 2.6, 6, 16, 10), ("gem", 10, 13.4, 14.4, 1.8, 4, 22, -20), ("ruby", 4.8, 13, 14.2, 1.6, 3.4, 18, 26))
        for i, (mat, x, y, z, w, h, ax, az) in enumerate(grown):
            with m.bone((ax, "x", (x, y, z)), (az, "z", (x, y, z))):
                m.box(f"crystal{i}", (x - w / 2, y - 1, z - w / 2), (x + w / 2, y + h, z + w / 2), mat, (45, "y", (x, y, z)), ("down",), 11)
                m.box(f"point{i}", (x - w * .28, y + h, z - w * .28), (x + w * .28, y + h + w * .5, z + w * .28), mat, (45, "y", (x, y, z)), ("down",), 11)
        # the head
        nod = [(-14 * bite, "x", (8, 9, 0))] + ([(-13, "x", (8, 9, 0))] if sit else [(-16 if t < .5 else -8, "x", (8, 9, 0))] if dig else [])
        with m.bone(*nod, shift=(0, 0, -2.5 * bite)):
            m.box("head", (3.6, 5, -7), (12.4, 12, 1), "hide"); m.box("brow", (3, 10.4, -7.8), (13, 13.2, 0), "shell"); m.box("snout", (5, 5.4, -10.6), (11, 9.4, -7), "hide"); m.box("nose", (6, 8, -11.4), (10, 10, -9.8), "nose")
            m.mirror("cheek", (2.6, 5, -4.6), (4.2, 10, -.4), "rock", (10, "y", (3.4, 7, -.4)))
            m.mirror("eye", (3.9, 8.5, -7.25), (5.9, 10.1, -6.9), "eye", glow=15); m.mirror("eyeside", (3.4, 8.5, -6.7), (3.65, 10.1, -4.9), "eye", glow=15)
            m.box("horn1", (6.9, 12.4, -8), (9.1, 14.6, -5.8), "gem", (24, "x", (8, 12.6, -7)), glow=11); m.box("horn2", (7.35, 14.4, -7.6), (8.65, 17, -6.3), "gem", (24, "x", (8, 12.6, -7)), glow=11)
            m.mirror("ear", (1.8, 10.6, -2.4), (3.6, 13.6, -1.4), "hide", (24, "z", (3.4, 11, -2)))
            with m.bone((24 * bite + (10 if dig else 0), "x", (8, 5.4, -2))):
                m.box("jaw", (5.2, 3.4, -9.8), (10.8, 5.4, -1.6), "rock"); m.mirror("tusk", (4.7, 4.4, -9.9), (5.9, 8, -8.6), "horn")
        wag = 9 * math.sin(2 * math.pi * t) if pose == "walk" else 0
        with m.bone((wag, "y", (8, 8, 17)), (-14 if sit else -6, "x", (8, 8, 17))):
            m.box("tail1", (6, 6, 16.8), (10, 10, 21.4), "hide"); m.box("tail2", (6.6, 6.4, 21), (9.4, 9.4, 24), "rock"); m.box("club", (4.8, 4.8, 23.4), (11.2, 11, 28.6), "shell")
            for i, (x, y, ax, az) in enumerate(((8, 10.4, -20, 0), (5.2, 8, 0, 80), (10.8, 8, 0, -80))):
                m.box(f"spike{i}", (x - .9, y, 25), (x + .9, y + 3.2, 26.8), "amber", (az, "z", (x, y, 26)) if az else (ax, "x", (x, y, 26)), ("down",), 11)


def firemane(m, pose, t):
    """Огнегрив: a lean black lion with a mane and tail of fire."""
    (fl, u1), (fr, u2), (bl, u3), (br, u4) = legs(pose, t, 34)
    bob = 0.5 * math.sin(4 * math.pi * t) if pose == "walk" else 0
    sit, bite = pose == "sit", t if pose == "bite" else 0
    tilt = [(38, "x", (8, 11, 17))] if sit else []
    drop = -5.4 if sit else 0
    lift = lambda y, z: 0.0
    for side, a, b in ((0, fl, u1), (1, fr, u2)):
        x = lambda v: v if side == 0 else 16 - v
        n = "lr"[side]
        up = (0, 0, 5.4) if sit else (0, 0, 0)
        with m.bone((a, "x", (8, 12, 2)), shift=up):
            m.box(f"thigh_{n}", (x(3), 6, -.4), (x(6.6), 14, 4), "hide")
            with m.bone((-46 * b, "x", (8, 6.6, 2))):
                m.box(f"shin_{n}", (x(3.5), 1, .2), (x(6.1), 7, 3.2), "hide"); m.box(f"paw_{n}", (x(3), 0, -1.6), (x(6.6), 2, 3.4), "belly")
                m.box(f"sock_{n}", (x(2.7), 2, 1.6), (x(6.9), 6.4, 1.6), "fire", glow=15); m.box(f"sockb_{n}", (x(4.8), 2, -.6), (x(4.8), 6.4, 4), "fire", glow=15)
                for i in range(3):
                    m.box(f"claw{i}_{n}", (x(3.2 + i * 1.2), 0, -2.4), (x(3.9 + i * 1.2), 1, -1.4), "claw", glow=8)
    for side, a, b in ((0, bl, u3), (1, br, u4)):
        x = lambda v: v if side == 0 else 16 - v
        n = "lr"[side]
        with m.bone((a if not sit else -62, "x", (8, 12, 16)), shift=(0, -6.4, 0) if sit else (0, 0, 0)):
            m.box(f"hip_{n}", (x(2.8), 6, 13.4), (x(6.8), 14.6, 18.8), "hide")
            with m.bone((40 * b if not sit else 62, "x", (8, 6.6, 17.4))):
                m.box(f"hock_{n}", (x(3.5), 1, 15.8), (x(6.1), 7, 18.6), "hide"); m.box(f"pad_{n}", (x(3), 0, 14), (x(6.6), 2, 18.6), "belly")
                m.box(f"heel_{n}", (x(2.7), 2, 17.2), (x(6.9), 6.4, 17.2), "fire", glow=15)
    with m.bone(*tilt, shift=(0, bob + drop, 0)):
        m.box("body", (3.9, 9, 4.4), (12.1, 16.4, 18.4), "hide"); m.box("belly", (4.5, 8.2, 5), (11.5, 9.4, 15), "belly"); m.box("chest", (3, 8, -2), (13, 17.6, 6), "hide"); m.box("breast", (4.6, 7.4, -3), (11.4, 14, -1.8), "belly")
        for i, z in enumerate((6.6, 10, 13.4)):  # fire along the spine
            m.box(f"ridge{i}", (8, 16, z - .6), (8, 20.4 - i * .8, z + 4.2), "fire", glow=15)
        nod = ([(-34, "x", (8, 15, -2))] if sit else []) + [(-10 * bite, "x", (8, 15, -2))]
        with m.bone(*nod, shift=(0, 0, -2.4 * bite)):
            flick = 5 * math.sin(2 * math.pi * t) if pose == "walk" else 0
            for ring, (z, r0, r1, w, back, n) in enumerate(((-3.4, 4.4, 10.4, 5.2, 24, 11), (-.6, 4.6, 12.6, 6, 40, 10), (2.6, 4.2, 12, 6, 54, 9))):
                for k in range(n):
                    a = 360 / n * (k + .5 * ring)
                    low = 0.72 if 130 < a % 360 < 230 else 1
                    with m.bone((a, "z", (8, 16, z)), (-back - flick * (1 if k % 2 else -1), "x", (8, 16 + r0, z))):
                        m.box(f"mane{ring}_{k % 4}", (8 - w / 2, 16 + r0 - 1, z), (8 + w / 2, 16 + r0 + (r1 - r0) * low * (1.25 if k % 2 else 1), z), "fire", glow=15)
            m.box("head", (4, 12.4, -8.6), (12, 19.8, -1.6), "hide"); m.box("muzzle", (5.4, 12.6, -12), (10.6, 16.4, -8.6), "belly"); m.box("nose", (6.7, 15.4, -12.6), (9.3, 16.9, -11.4), "nose"); m.box("bridge", (6.4, 16, -11), (9.6, 18, -8), "hide")
            m.mirror("eye", (4.6, 16.5, -8.95), (6.4, 18, -8.55), "eye", glow=15); m.mirror("ear", (3.4, 18.4, -5.4), (5.6, 21.6, -4.2), "hide", (18, "z", (4.6, 19, -5)))
            m.mirror("horn1", (4.4, 19.2, -8), (6, 22, -6.4), "horn", (20, "z", (5, 19.4, -7)), glow=6); m.mirror("horn2", (3.6, 21.6, -7.8), (4.8, 25.4, -6.6), "horn", (-8, "z", (4, 22, -7)), glow=9)
            with m.bone((26 * bite, "x", (8, 13, -7))):
                m.box("jaw", (5.7, 11.2, -11.4), (10.3, 12.8, -4), "hide")
            m.mirror("fang", (5.7, 11.2, -11.9), (6.7, 13, -11), "claw", glow=6)
        wag = 14 * math.sin(2 * math.pi * t) if pose == "walk" else 8
        with m.bone((wag, "y", (8, 15, 18)), (-44 if sit else -28, "x", (8, 15, 18))):
            m.box("tail1", (7, 14, 17.6), (9, 16, 24), "hide")
            with m.bone((-34, "x", (8, 15, 24))):
                m.box("tail2", (7.2, 14.2, 23.4), (8.8, 15.8, 29.4), "hide")
                for i, a in enumerate((0, 60, 120)):
                    m.box(f"torch{i}", (4.4, 15, 26.6), (11.6, 15, 37), "fire", (a, "z", (8, 15, 0)), glow=15)


def frostfang(m, pose, t):
    """Ледоклык: a white sabre-tooth, heavy in the shoulders, with ice on its back."""
    (fl, u1), (fr, u2), (bl, u3), (br, u4) = legs(pose, t, 27)
    bob = 0.4 * math.sin(4 * math.pi * t) if pose == "walk" else 0
    sit, bite = pose == "sit", t if pose == "bite" else 0
    for side, a, b in ((0, fl, u1), (1, fr, u2)):
        x = lambda v: v if side == 0 else 16 - v
        n = "lr"[side]
        with m.bone((a, "x", (8, 10, 2.4)), shift=(0, 0, 3.6) if sit else (0, 0, 0)):
            m.box(f"thigh_{n}", (x(1.2), 5, -.8), (x(6.6), 14, 5.2), "hide")
            with m.bone((-34 * b, "x", (8, 5.6, 2.4))):
                m.box(f"shin_{n}", (x(1.7), 1.2, -.2), (x(6.2), 6, 4.4), "hide"); m.box(f"paw_{n}", (x(1.1), 0, -2.2), (x(6.8), 2.4, 4.8), "belly"); m.box(f"lock_{n}", (x(.9), 1.6, 5), (x(6.6), 7, 5), "fringe"); m.box(f"lockb_{n}", (x(.9), 2, -.4), (x(.9), 8, 5), "fringe")
                for i in range(3):
                    m.box(f"claw{i}_{n}", (x(1.6 + i * 1.8), 0, -3.4), (x(2.7 + i * 1.8), 1.2, -2), "claw")
    for side, a, b in ((0, bl, u3), (1, br, u4)):
        x = lambda v: v if side == 0 else 16 - v
        n = "lr"[side]
        with m.bone((a if not sit else -58, "x", (8, 9, 15.6)), shift=(0, -4.6, 0) if sit else (0, 0, 0)):
            m.box(f"hip_{n}", (x(1.6), 5, 12.6), (x(6.6), 13, 18.6), "hide")
            with m.bone((28 * b if not sit else 58, "x", (8, 5.6, 16.6))):
                m.box(f"hock_{n}", (x(2.1), 1.2, 14.4), (x(6.2), 6, 18.4), "hide"); m.box(f"pad_{n}", (x(1.5), 0, 12.4), (x(6.7), 2.4, 18.6), "belly")
    tilt = [(30, "x", (8, 9, 17))] if sit else []
    with m.bone(*tilt, shift=(0, bob - (3.6 if sit else 0), 0)):
        m.box("body", (2.6, 7, 6), (13.4, 16.4, 19), "hide"); m.box("hump", (1.8, 7.4, -2.6), (14.2, 19, 8), "hide"); m.box("ruff", (3, 6.2, -3.6), (13, 15, -1.6), "belly")
        m.mirror("skirt", (2.4, 3.6, 6.4), (2.4, 10, 18.6), "fringe"); m.mirror("bib", (1.6, 3.8, -2), (1.6, 11, 7.6), "fringe"); m.box("beard", (3.4, 2.6, -3.2), (12.6, 9, -3.2), "fringe")
        ice = ((8, 18.6, 1, 3, 9, -18, 0), (4.4, 18, 2.4, 2.4, 6.6, -14, 26), (11.6, 18, 2.4, 2.4, 6.6, -14, -26), (6.4, 18.2, 5.6, 2, 5.6, 10, 10), (9.8, 18, 5.8, 2, 5, 8, -14), (8, 16, 10.6, 2.6, 6.6, 20, 4), (5.2, 15.8, 11.6, 1.8, 4.2, 18, 26), (10.8, 15.8, 11.4, 1.8, 4.4, 18, -26), (8, 15.8, 15.6, 2, 4.8, 30, -4))
        for i, (x, y, z, w, h, ax, az) in enumerate(ice):
            with m.bone((ax, "x", (x, y, z)), (az, "z", (x, y, z))):
                m.box(f"ice{i}", (x - w / 2, y - 1.4, z - w / 2), (x + w / 2, y + h * .72, z + w / 2), "ice", (45, "y", (x, y, z)), ("down",), 7); m.box(f"tip{i}", (x - w * .27, y + h * .72, z - w * .27), (x + w * .27, y + h, z + w * .27), "ice", (45, "y", (x, y, z)), ("down",), 9)
        nod = ([(-26, "x", (8, 14, -2))] if sit else []) + [(-16 * bite, "x", (8, 14, -2))]
        with m.bone(*nod, shift=(0, 0, -2.6 * bite)):
            m.box("head", (3.6, 9.6, -9.6), (12.4, 17.6, -1.6), "hide"); m.box("muzzle", (5, 9.8, -13), (11, 13.8, -9.6), "belly"); m.box("nose", (6.6, 12.6, -13.6), (9.4, 14.2, -12.4), "nose"); m.box("bridge", (6, 13.4, -12), (10, 15.8, -9), "hide")
            m.mirror("cheek", (2.6, 8.2, -7), (4.2, 14.4, -2), "belly", (12, "y", (3.6, 10, -2))); m.mirror("tuft", (2.2, 5.6, -6.6), (2.2, 12, -1.4), "fringe", (10, "y", (2.2, 10, -2)))
            m.mirror("eye", (4.1, 14.2, -9.95), (6, 15.6, -9.55), "eye", glow=15); m.mirror("ear", (2.8, 16.4, -5.6), (5.6, 19.6, -4), "hide", (14, "z", (4.4, 17, -5))); m.mirror("inner", (3.4, 16.9, -5.8), (5, 18.8, -5.5), "nose", (14, "z", (4.4, 17, -5)))
            m.mirror("sabre1", (5, 5.4, -12.8), (6.7, 10.6, -11.1), "horn", (-6, "x", (5.8, 10, -12)), glow=5); m.mirror("sabre2", (5.3, 2.4, -12.3), (6.4, 5.6, -11.2), "horn", (-12, "x", (5.8, 10, -12)), glow=5)
            m.box("crown", (7, 17, -9), (9, 21, -7), "ice", (-26, "x", (8, 17, -8)), ("down",), 7)
            with m.bone((24 * bite, "x", (8, 10, -7))):
                m.box("jaw", (6, 7.8, -12), (10, 9.8, -4), "belly")
        wag = 12 * math.sin(2 * math.pi * t) if pose == "walk" else 6
        with m.bone((wag, "y", (8, 13, 19)), (-24 if sit else 18, "x", (8, 13, 19))):
            m.box("tail1", (6.4, 11, 18.4), (9.6, 14.2, 23), "hide"); m.box("tail2", (5.8, 10.4, 22.6), (10.2, 14.8, 26.4), "belly")
            for i, (dx, a) in enumerate(((0, 0), (-1.4, 24), (1.4, -24))):
                m.box(f"icicle{i}", (7.2 + dx, 11.8, 25.8), (8.8 + dx, 13.4, 31), "ice", (a, "y", (8 + dx, 12, 26)), glow=7)


def woodward(m, pose, t):
    """Лесной страж: a stag grown out of bark and moss, crowned with living branches."""
    (fl, u1), (fr, u2), (bl, u3), (br, u4) = legs(pose, t, 28)
    bob = 0.5 * math.sin(4 * math.pi * t) if pose == "walk" else 0
    sit, bite = pose == "sit", t if pose == "bite" else 0
    down = -9.4 if sit else 0
    for k, (a, b, z, front) in enumerate(((fl, u1, 2, 1), (fr, u2, 2, 1), (bl, u3, 14.6, 0), (br, u4, 14.6, 0))):
        side = k % 2
        x = lambda v: v if side == 0 else 16 - v
        n = "fb"[1 - front] + "lr"[side]
        with m.bone((a if not sit else (-82 if front else 78), "x", (8, 14, z)), shift=(0, down, 0)):
            m.box(f"thigh_{n}", (x(3.4), 9, z - 2.2), (x(6.8), 16.4, z + 2.4), "mossy" if front else "bark")
            with m.bone(((-52 if front else 44) * b if not sit else (150 if front else -150), "x", (8, 9.4, z))):
                m.box(f"shin_{n}", (x(4.1), 2, z - 1.1), (x(6.3), 10, z + 1.3), "bark"); m.box(f"knee_{n}", (x(3.8), 7.6, z - 1.5), (x(6.6), 9.8, z + 1.6), "mossy"); m.box(f"hoof_{n}", (x(3.8), 0, z - 1.9), (x(6.6), 2.4, z + 1.7), "hoof"); m.box(f"tuft_{n}", (x(3.4), 2, z + 1.6), (x(7), 5.6, z + 1.6), "leaf")
    with m.bone(shift=(0, bob + down, 0)):
        m.box("body", (3.4, 12, 2.6), (12.6, 20.4, 17.6), "mossy"); m.box("chest", (2.9, 11.4, -2.4), (13.1, 21.4, 4.4), "rune"); m.box("back", (2.9, 20, -1.6), (13.1, 21.8, 17), "leaf"); m.box("rump", (3, 13, 15.6), (13, 21, 18.6), "mossy")
        m.mirror("mantle", (2.6, 13.4, -1), (2.6, 21.4, 16.6), "bloom", (-7, "z", (2.6, 21, 0))); m.box("apron", (3.4, 6.6, -2.8), (12.6, 14, -2.8), "leaf", (8, "x", (8, 14, -2.8)))
        m.mirror("root", (2.2, 15, 1), (3.8, 19, 9), "bark", (-12, "x", (3, 17, 5)))
        for i, (x, y, z, s) in enumerate(((5, 21.6, 12, 1.2), (10.6, 21.6, 9.4, .95), (7, 21.6, 15.4, .8), (11.2, 21.4, 14, .7))):  # mushrooms
            m.box(f"stem{i}", (x - .7 * s, y, z - .7 * s), (x + .7 * s, y + 2.4 * s, z + .7 * s), "stem"); m.box(f"cap{i}", (x - 2 * s, y + 2.2 * s, z - 2 * s), (x + 2 * s, y + 3.8 * s, z + 2 * s), "cap", glow=3); m.box(f"dot{i}", (x - .7 * s, y + 3.7 * s, z - .9 * s), (x + .5 * s, y + 4 * s, z + .3 * s), "stem")
        nod = [(-34 * bite, "x", (8, 18, -1))]
        with m.bone(*nod):
            with m.bone((-28, "x", (8, 18, -1))):
                m.box("neck", (5, 16, -4.4), (11, 28.4, 1.4), "mossy"); m.box("scruff", (4, 16, -.4), (12, 28, 2.4), "leaf"); m.box("throat", (4.6, 14, -4.8), (11.4, 22, -4.8), "leaf")
            with m.bone(shift=(0, 0, -5.4)):
                m.box("head", (4.8, 24, -5.6), (11.2, 30, 1), "bark"); m.box("mask", (5.2, 23.4, -10.4), (10.8, 27.6, -5.4), "mask"); m.box("forehead", (5.6, 27, -8.4), (10.4, 30.6, -5.2), "mask", (-22, "x", (8, 28, -5.6))); m.box("nose", (6.4, 25.6, -11), (9.6, 27.4, -9.8), "hoof"); m.box("chin", (6, 22.2, -9.2), (10, 23.8, -4), "bark")
                m.mirror("eye", (4.55, 26.6, -6.2), (5.4, 28.4, -4.2), "eye", glow=15); m.mirror("ear", (0.2, 26.8, -1.6), (5, 29, -.4), "leaf", (22, "z", (5, 28, -1))); m.box("beard", (6, 18.4, -6.6), (10, 23, -6.6), "leaf")
                for side in (0, 1):  # antlers
                    s = lambda v: v if side == 0 else 16 - v
                    g = 1 if side == 0 else -1
                    n = "lr"[side]
                    with m.bone((26 * g, "z", (s(6), 29.4, -2))):
                        m.box(f"antler1_{n}", (s(5.1), 29, -2.8), (s(6.9), 36, -1), "horn"); m.box(f"tine1_{n}", (s(5.4), 31.6, -7), (s(6.6), 32.8, -2), "horn", (18, "x", (s(6), 32, -2)))
                        with m.bone((22 * g, "z", (s(6), 35.4, -2))):
                            m.box(f"antler2_{n}", (s(5.3), 35, -2.6), (s(6.7), 41.4, -1.2), "horn"); m.box(f"crownleaf_{n}", (s(3.6), 39.4, -4.2), (s(8.2), 43, .6), "bloom")
                        with m.bone((-38 * g, "z", (s(6), 34, -2))):
                            m.box(f"antler3_{n}", (s(5.4), 33.6, -2.5), (s(6.6), 39, -1.3), "horn"); m.box(f"budleaf_{n}", (s(4.2), 37.4, -3.6), (s(7.8), 40.4, 0), "leaf")
                        m.box(f"moss_{n}", (s(4.4), 32.4, -3.3), (s(5.2), 36.8, -.6), "leaf")
        wag = 10 * math.sin(2 * math.pi * t) if pose == "walk" else 0
        with m.bone((wag, "y", (8, 19, 18)), (-38, "x", (8, 19, 18))):
            m.box("tail", (6.6, 17.6, 17.6), (9.4, 20, 21.6), "bark"); m.box("brush", (5, 16.4, 20.4), (11, 21.4, 26), "bloom")


def stormwing(m, pose, t):
    """Грозовик: a small dragon on two legs with wings and horns of lightning."""
    sit, bite, dig = pose == "sit", t if pose == "bite" else 0, pose == "dig"
    (l, u1), (r, u2) = (swing(t, 0, 36), swing(t, .5, 36)) if pose == "walk" else ((0, 0), (0, 0))
    if dig:
        l, r = (-40, 22) if t < .5 else (22, -40)
    bob = 0.7 * math.sin(4 * math.pi * t) if pose == "walk" else 0
    down = -5.6 if sit else 0
    for side, a, b in ((0, l, u1), (1, r, u2)):
        x = lambda v: v if side == 0 else 16 - v
        n = "lr"[side]
        with m.bone((a if not sit else -44, "x", (8, 13, 8)), shift=(0, down, 0)):
            m.box(f"thigh_{n}", (x(1.9), 7.6, 4.8), (x(5.7), 15, 10.8), "scale", (-18, "x", (8, 13, 8)))
            with m.bone((44 * b + (44 if sit else 0), "x", (8, 8, 9))):
                m.box(f"shin_{n}", (x(2.7), 3, 8), (x(4.9), 9.4, 10.6), "scale", (24, "x", (8, 9, 9))); m.box(f"ankle_{n}", (x(2.9), .6, 6.2), (x(4.7), 5, 8.2), "scale", (-14, "x", (8, 3, 7)))
                for i, a2 in enumerate((22, 0, -22)):
                    m.box(f"toe{i}_{n}", (x(3.2), 0, 1.6), (x(4.5), 1.4, 6.8), "claw", (a2 * (1 if side == 0 else -1), "y", (x(3.8), 0, 6.8)))
                m.box(f"spur_{n}", (x(3.3), 0, 7.8), (x(4.3), 1.2, 10.4), "claw")
    lean = 26 if sit else -6 if pose == "walk" else -2
    with m.bone((lean, "x", (8, 13, 9)), shift=(0, bob + down, 0)):
        m.box("body", (3.4, 9.6, 0), (12.6, 18, 13), "vein"); m.box("belly", (4.4, 8.8, -.6), (11.6, 11, 12), "belly"); m.box("breast", (4, 9.4, -2.4), (12, 17, 1), "belly"); m.box("rump", (4.2, 10.4, 12), (11.8, 17, 16), "scale")
        for i, z in enumerate((-.6, 3.2, 7, 10.8, 14)):  # a comb of lightning along the back
            h = (3.4, 4.6, 4.8, 4, 3)[i]
            m.box(f"comb{i}", (7.4, 17, z), (8.6, 17.4 + h, z + 2), "bolt", (28, "x", (8, 17.4, z)), ("down",), 13)
        nod = [(-24 if sit else 0, "x", (8, 15, -1)), (-20 * bite, "x", (8, 15, -1))]
        with m.bone(*nod, shift=(0, 0, -2 * bite)):
            with m.bone((-34, "x", (8, 15, -1))):
                m.box("neck1", (5, 13, -4.4), (11, 21, .6), "scale"); m.box("neck1b", (5.6, 13, -5), (10.4, 21, -4.2), "belly")
                with m.bone((26, "x", (8, 20.6, -2))):
                    m.box("neck2", (5.6, 19.6, -4.2), (10.4, 26.4, .2), "scale"); m.box("neck2b", (6.2, 19.6, -4.8), (9.8, 26, -4), "belly"); m.box("comb5", (7.4, 21, 0), (8.6, 24.4, 2.4), "bolt", (14, "x", (8, 21, 0)), glow=13)
            with m.bone(shift=(0, 1.2, -6.2)):
                m.box("head", (4.4, 22.4, -7), (11.6, 28.4, .6), "scale"); m.box("snout", (5.4, 22.6, -12.4), (10.6, 26, -7), "scale"); m.box("nostrils", (6, 25.6, -12), (10, 26.6, -9.6), "vein")
                m.mirror("eye", (4.1, 25.4, -6.4), (4.5, 27.2, -3.8), "eye", glow=15); m.mirror("eyefront", (4.6, 25.6, -7.3), (6, 27, -6.9), "eye", glow=15); m.mirror("browridge", (3.8, 27.2, -7.4), (6.4, 28.8, -1), "scale")
                for i, (x, y, z, l1, ax, az) in enumerate(((5, 27.6, -1.4, 6, -52, 14), (3.8, 25.6, -.4, 4.4, -66, 34))):  # jagged horns
                    m.mirror(f"horn{i}a", (x - .9, y, z - .9), (x + .9, y + l1 * .6, z + .9), "horn", (ax * -1, "x", (x, y, z)), glow=9)
                    m.mirror(f"horn{i}b", (x - .6, y + l1 * .5, z - 2.0), (x + .6, y + l1 * 1.25, z - .8), "bolt", (ax * -1 + 14, "x", (x, y, z)), glow=13)
                with m.bone((26 * bite, "x", (8, 22.8, -3))):
                    m.box("jaw", (5.8, 20.8, -11.4), (10.2, 22.8, -1), "belly")
                m.mirror("tooth", (5.6, 21.4, -12), (6.6, 23, -11), "claw"); m.box("beak", (7.3, 21.8, -13), (8.7, 24.2, -11.8), "horn")
        # wings: folded, half open when it runs
        beat = 16 * math.sin(4 * math.pi * t) if pose == "walk" else 0
        open_ = 34 + beat if pose == "walk" else 58 * bite if bite else 0
        for side in (0, 1):
            x = lambda v: v if side == 0 else 16 - v
            g = 1 if side == 0 else -1
            n = "lr"[side]
            with m.bone((-(62 - open_) * g * -1, "z", (x(3.6), 17, 2)), (-30 * g + 16 * g * (open_ / 60), "y", (x(3.6), 17, 2))):
                m.box(f"wingarm_{n}", (x(-6), 16.2, 1), (x(3.8), 18, 2.8), "scale"); m.box(f"web1_{n}", (x(-6), 17, 2.4), (x(3.6), 17, 13), "wing")
                with m.bone(((-58 + open_ * .8) * g * -1, "y", (x(-6), 17, 2))):
                    m.box(f"wingtip_{n}", (x(-18), 16.4, 1.2), (x(-5.6), 17.8, 2.6), "scale"); m.box(f"web2_{n}", (x(-17.6), 17.1, 2.4), (x(-6), 17.1, 12), "wing"); m.box(f"hook_{n}", (x(-6.8), 16.4, -1.6), (x(-5.4), 17.8, 1.4), "horn", glow=9)
        sway = 12 * math.sin(2 * math.pi * t) if pose == "walk" else 6
        with m.bone((sway * .5, "y", (8, 14, 16)), (-30 if sit else -4, "x", (8, 14, 16))):
            m.box("tail1", (5.4, 11.4, 15.4), (10.6, 16, 21.6), "scale"); m.box("comb6", (7.4, 15.4, 17), (8.6, 18.6, 19), "bolt", (28, "x", (8, 16, 17)), glow=13)
            with m.bone((sway, "y", (8, 14, 21)), (12, "x", (8, 14, 21))):
                m.box("tail2", (6.2, 12, 21), (9.8, 15.2, 27.4), "vein"); m.box("comb7", (7.5, 14.8, 23), (8.5, 17.4, 24.8), "bolt", (28, "x", (8, 15, 23)), glow=13)
                with m.bone((sway, "y", (8, 14, 27)), (10, "x", (8, 14, 27))):
                    m.box("tail3", (6.9, 12.6, 27), (9.1, 14.6, 31), "scale")
                    m.box("bolt1", (7.5, 11.6, 30.4), (8.5, 16.4, 33.4), "bolt", glow=14); m.box("bolt2", (7.5, 14.2, 32.4), (8.5, 18.2, 35), "bolt", glow=14); m.box("bolt3", (7.5, 9.4, 32), (8.5, 13, 34.4), "bolt", glow=14)


def harness(m, beast, stage, sit):
    """What the beast wears once it has grown: steel, then gold. Stands still on the body, so it needs no walk of its own."""
    metal_ = "steel" if stage == 1 else "gold"
    big = stage == 2
    if beast == "stonemaw":
        with m.bone(*([(15, "x", (8, 5, 16))] if sit else []), shift=(0, -2 if sit else 0, 0)):
            m.mirror("plate1", (-1, 7, .6), (.8, 12.4, 7.4), metal_, (-8, "z", (0, 12, 0))); m.mirror("plate2", (-1.6, 7, 9), (.4, 12, 15.6), metal_, (-8, "z", (0, 12, 0)))
            if big:
                m.mirror("spike1", (-3.4, 9, 3), (-.8, 10.6, 4.8), metal_); m.mirror("spike2", (-4, 8.6, 11.4), (-1.4, 10.2, 13.2), metal_)
    elif beast == "firemane":
        with m.bone(*([(38, "x", (8, 11, 17))] if sit else []), shift=(0, -5.4 if sit else 0, 0)):
            m.box("saddle", (3.4, 15.8, 6.4), (12.6, 17.2, 15.6), metal_); m.mirror("flank", (3, 11, 7), (4.4, 16, 15), metal_); m.box("strap", (3.7, 8, 9.6), (12.3, 16, 11.6), "strap", skip=("up", "north", "south"))
            if big:
                m.mirror("wing1", (2.2, 15, 7), (3.6, 19.6, 9.4), metal_, (30, "x", (3, 15, 8))); m.mirror("wing2", (2.2, 14.6, 11), (3.6, 18.4, 13), metal_, (30, "x", (3, 15, 12)))
    elif beast == "frostfang":
        with m.bone(*([(30, "x", (8, 9, 17))] if sit else []), shift=(0, -3.6 if sit else 0, 0)):
            m.mirror("pauldron", (.4, 11, -2), (2.6, 19.6, 6), metal_, (-6, "z", (2, 19, 0))); m.box("collar", (3.4, 17.6, -3), (12.6, 19.8, -.6), metal_); m.mirror("flank", (1.4, 9.6, 9), (2.9, 15.6, 17), metal_)
            if big:
                m.mirror("spike1", (-2.2, 15, 0), (.6, 16.8, 1.8), metal_, (24, "z", (.6, 16, 0))); m.mirror("spike2", (-2, 12.4, 3), (.6, 14, 4.6), metal_, (12, "z", (.6, 13, 0)))
    elif beast == "woodward":
        with m.bone(shift=(0, -9.4 if sit else 0, 0)):
            m.box("breastplate", (3.4, 13, -4), (12.6, 20.6, -2.2), metal_); m.mirror("shoulder", (1.2, 15, -2.4), (3, 21.4, 4), metal_, (-8, "z", (2.8, 21, 0))); m.mirror("flank", (1.8, 14.4, 7), (3.2, 20, 15), metal_, (-6, "z", (2.8, 20, 0)))
            if big:
                m.mirror("spike1", (-.6, 19, -1), (1.6, 21, 1), metal_, (30, "z", (1.6, 20, 0))); m.box("medal", (6.4, 14.6, -5), (9.6, 18.4, -3.8), metal_)
    else:
        with m.bone((26 if sit else -2, "x", (8, 13, 9)), shift=(0, -5.6 if sit else 0, 0)):
            m.box("saddle", (3, 17.4, 1.8), (13, 18.6, 10.4), metal_, skip=()); m.mirror("flank", (2.4, 11, 3), (3.8, 17, 10), metal_); m.box("bib", (4.6, 10.4, -3.4), (11.4, 16.2, -2.2), metal_)
            if big:
                m.mirror("spike1", (.4, 13, 4), (2.6, 14.6, 5.6), metal_); m.mirror("spike2", (.4, 13, 7.6), (2.6, 14.6, 9.2), metal_); m.box("medal", (6.4, 11.4, -4.2), (9.6, 15, -3.2), metal_)


BODY = {f.__name__: f for f in (stonemaw, firemane, frostfang, woodward, stormwing)}
BEASTS = list(BODY)


def build(name):
    """(models of the poses, models of the worn metal {(stage, sitting): model}); each set shares one texture."""
    frames = []
    for pose, t in POSES:
        m = Model(2, SIZE, FIT)
        BODY[name](m, pose, t)
        frames.append(m)
    frames[0].layout(frames[1:])
    frames[0].texture(lambda mat, f, w, h, who: SKINS[name][mat](f, w, h, who))
    worn = {}
    for stage in (1, 2):
        for sit in (0, 1):
            worn[stage, sit] = Model(2, 128, FIT)
            harness(worn[stage, sit], name, stage, sit)
    first = worn[1, 0]
    for m in worn.values():  # steel and gold are different pictures of the same boxes
        for b in m.boxes:
            b["name"] += "_" + b["mat"]
    first.layout(list(worn.values())[1:])
    first.texture(lambda mat, f, w, h, who: SKINS[name][mat](f, w, h, who))
    for m in frames:
        m.image = frames[0].image
    for m in worn.values():
        m.image = first.image
    return frames, worn


def together(a, b):
    """Two models as one, for pictures only."""
    m = Model(2, max(a.size, b.size) * 2, FIT)
    m.image = Image.new("RGBA", (m.size, m.size))
    m.image.paste(a.image, (0, 0)); m.image.paste(b.image, (0, m.size // 2))
    m.at = {**a.at, **{k: (x, y + m.size // 2, w, h, mat) for k, (x, y, w, h, mat) in b.at.items()}}
    m.boxes = a.boxes + b.boxes
    return m


if __name__ == "__main__":
    import sys
    who = sys.argv[2:] or BEASTS
    w, h = 300, 260
    views = [(0, 32, 14), (0, 150, 14), (0, 90, 4), (9, 35, 14), (3, 60, 10)]
    sheet = Image.new("RGBA", (w * len(views), h * len(who)), (112, 128, 112, 255))
    for j, n in enumerate(who):
        frames, worn = build(n)
        for i, (f, yaw, pitch) in enumerate(views):
            sheet.alpha_composite(frames[f].render((w, h), 5.0, yaw, pitch, (8, 16, 8)), (i * w, j * h))
        print(n, len(frames[0].boxes), "boxes")
    sheet.save(sys.argv[1])
