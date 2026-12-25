"""Those who hunt the player: five hostile mobs and five bosses, their bodies, skins and poses. Made of the same boxes on bones
as the beasts (bodies.py)."""
import math

import numpy as np

from bodies import BONE, FIRE, GOLD, ICE, LEAF, STEEL, bark, crystal, eye, flame, fringe, fur, horn, leaves, membrane, metal, noise, plain, scales, seeded, stone, swing, toned
from draw import ramp
from model import Model

WALK = 8
MOB_POSES = [("idle", 0.0)] + [("walk", i / WALK) for i in range(WALK)] + [("raise", 1.0), ("hit", 0.4), ("hit", 1.0)]
BOSS_POSES = MOB_POSES + [("cast", 1.0), ("fall", 1.0)]
RAISE, HIT, CAST, FALL = 9, 10, 12, 13

VIOLET = ramp("2d0a4a 5f1c8f a03be0 d98bff f8e4ff")
TEAL = ramp("0a4f58 12939a 2bd9cf 7dfbe6 e6fffa")
VENOM = ramp("0f3a08 2f8a12 74e02a c1ff6a f4ffd8")
BOLT = ramp("a86a00 ffc21a ffe04a fff4a0 ffffff")
CHAR = ramp("0c0809 1a1213 2b1e1f 41302f 5c4643")
SLATE = ramp("17181d 272a32 3a3f4a 545b69 737c8c 98a2b3")


# ------------------------------------------------------------------ skins
def molten(dark, hot):
    """Black crust with fire shining through its cracks."""
    def paint(face, w, h, name):
        rng = seeded(name, face)
        n = max(3, w * h // 26)
        px, py, pt = rng.random(n) * w, rng.random(n) * h, rng.random(n)
        y, x = np.mgrid[0:h, 0:w] + 0.5
        d = np.sort(np.hypot(x[..., None] - px, y[..., None] - py), axis=2)
        who = np.argmin(np.hypot(x[..., None] - px, y[..., None] - py), axis=2)
        gap = d[..., 1] - d[..., 0]
        out = toned((0.45 + 0.4 * (pt[who] - 0.5) + 0.12 * (rng.random((h, w)) - 0.5)).clip(0.02, 0.97), dark)
        warm = noise(w, h, rng, 7) > 0.36
        out[(gap < 1.5) & warm, :3] = hot[1]
        out[(gap < 0.85) & warm, :3] = hot[3]
        return out
    return paint


def runes(base, glow):
    """Stone with rows of cut signs that shine."""
    def paint(face, w, h, name):
        out = base(face, w, h, name)
        rng = seeded(name, face + "signs")
        if w < 6 or h < 6 or face in ("up", "down"):
            return out
        for top in range(2, h - 4, 7):
            for left in range(2, w - 3, 5):
                sign = rng.random((4, 3)) < 0.56
                sign[:, 1] |= rng.random(4) < 0.4
                for j in range(4):
                    for i in range(3):
                        if sign[j, i] and top + j < h - 1 and left + i < w - 1:
                            out[top + j, left + i, :3] = glow[3 if (i + j) % 2 else 2]
        return out
    return paint


def cloth(r, edge):
    """A torn robe with a bright hem and folds."""
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        low = h - 1.5 - 2.6 * np.abs(np.sin(x * 0.9 + rng.random() * 6)) * (h > 8)
        t = 0.46 + 0.2 * np.sin(x * 1.1 + rng.random() * 6) - 0.2 * y / h + 0.08 * (rng.random((h, w)) - 0.5)
        out = toned(t.clip(0.02, 0.97), r, y <= low)
        m = (y > low - 2) & (y <= low)
        out[m, :3] = edge[3]
        return out
    return paint


def frosted(r):
    """Ice with white frost on its edges and long scratches of light."""
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        t = 0.42 + 0.2 * noise(w, h, rng, 6) + 0.16 * (((x + y + int(rng.integers(0, 9))) % 9) < 2) - 0.14 * y / max(h - 1, 1)
        e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
        t = np.where((e == 0) & (rng.random((h, w)) < 0.75), 0.93, t)
        return toned(t.clip(0.05, 0.98), r)
    return paint


def blade(r, edge):
    """A sword's blade: dark middle, bright edges."""
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w]
        e = np.minimum(x, w - 1 - x) if h >= w else np.minimum(y, h - 1 - y)
        out = toned((0.45 + 0.1 * (rng.random((h, w)) - 0.5) + 0.14 * (e == 1)).clip(0.02, 0.97), r)
        out[e == 0, :3] = edge[3]
        out[(e == 1) & (rng.random((h, w)) < 0.35), :3] = edge[2]
        return out
    return paint


def cap(r, spot):
    """A toadstool's hat with shining spots."""
    def paint(face, w, h, name):
        rng = seeded(name, face)
        y, x = np.mgrid[0:h, 0:w] + 0.5
        out = toned((0.55 + 0.25 * (noise(w, h, rng, 6) - 0.5) - 0.2 * (y / h) * (face not in ("up", "down"))).clip(0.02, 0.97), r)
        if face != "down":
            for _ in range(max(1, w * h // 95)):
                i, j, q = rng.random() * w, rng.random() * h, 1.1 + rng.random() * 1.7
                d = np.hypot(x - i, y - j)
                out[d < q, :3] = spot[2]
                out[d < q * 0.6, :3] = spot[4]
        else:
            m = np.floor(np.arctan2(y - h / 2, x - w / 2) * 7) % 2 == 0
            out[m, :3] = spot[0]
        return out
    return paint


def grin(dark, tooth):
    """A mouth full of teeth, seen from the front."""
    def paint(face, w, h, name):
        y, x = np.mgrid[0:h, 0:w]
        out = toned(np.full((h, w), 0.05), dark)
        k = np.abs((x % 4) - 1.5)
        out[(y < (h * 0.42 - k * 1.4)) | (y > h - 1 - (h * 0.42 - np.abs(((x + 2) % 4) - 1.5) * 1.4)), :3] = tooth[3]
        return out
    return paint


SKINS = {
    "shardling": {"rock": stone(SLATE, None, VIOLET), "gem": crystal(VIOLET), "shin": crystal(ramp("1b1030 3b1d63 6b35a8 b06cf0 ecd0ff")), "eye": eye(ramp("6b0030 ff2d7a ff8fc0 ffe0ee ffffff")), "fang": horn(ramp("5f1c8f a03be0 d98bff f8e4ff"))},
    "cinderling": {"char": molten(CHAR, FIRE), "skull": plain(ramp("4a3a30 7d6650 b29a78 dccaa2 f6ecca"), 0.55), "fire": flame(FIRE), "lava": crystal(ramp("d63a0c ff7a18 ffb52e ffe573 fffbd6")), "eye": eye(ramp("8a1206 ff7a18 ffe573 fffbd6 ffffff")), "horn": horn(ramp("140b0c 2b1e1f 5c3a2f a85a2a ffb52e")), "dark": plain(CHAR, 0.2)},
    "rimeguard": {"steel": metal(ramp("101c2e 1f3450 35557a 5b84ad 93bbdc d6efff"), ICE), "ice": crystal(ICE), "frost": frosted(ICE), "cloth": cloth(ramp("0c1626 15263f 21395c 345680"), ICE), "fur": fringe(ramp("7f9ab8 a5bfd8 cadfee e9f4fb ffffff")), "eye": eye(ramp("04325e 0fa0ff 7fdcff e4faff ffffff")), "dark": plain(ramp("060a12 0c1524 14233a"), 0.3), "blade": blade(ramp("2a6fae 4fa8dc 8ad8f6 c4f2ff"), ramp("8ad8f6 c4f2ff e4faff ffffff"))},
    "rotling": {"bark": bark(ramp("1a1410 2d231a 453627 614d37 80674a"), LEAF), "root": bark(ramp("1a1410 2d231a 453627 614d37 80674a")), "cap": cap(ramp("3a0b2c 6b1746 a12a5e d2527c f090a8"), VENOM), "gill": plain(ramp("6b5a4a 9a8468 c9b48e e8d9b4"), 0.5), "eye": eye(ramp("0f4a08 6dff2a c1ff8a f4ffe4 ffffff")), "mouth": grin(ramp("08110a 12240f"), ramp("6b5a3a a89262 d8c48e f4e8c0")), "vine": leaves(LEAF)},
    "voltwisp": {"core": crystal(BOLT), "plate": metal(ramp("2a1a12 5a3320 96532c c97b42 eba96c ffe0b8"), TEAL), "patina": metal(ramp("0f3a34 1f6a5c 3a9a84 6fcab0 b8f0de"), BOLT), "bolt": crystal(ramp("3157c4 4f82ec 8db8ff d0e4ff ffffff")), "eye": eye(ramp("5a3c00 ffe14a fff4a8 ffffff ffffff"))},
    "gromm": {"rock": stone(SLATE, LEAF, None, 7), "bare": stone(ramp("23262b 3a3f47 565d67 767e89 9aa2ac c0c7cf"), None, None, 7), "rune": runes(stone(ramp("1c1e22 2f3339 484e56 666d76 8a919a"), None, None, 7), TEAL), "gem": crystal(TEAL), "amber": crystal(ramp("6b3206 c26a0c ffa726 ffd473 fff5d0")), "eye": eye(ramp("0b3b3d 0fd6c4 8dffee e8fffb ffffff")), "steel": metal(STEEL, TEAL), "gold": metal(GOLD, TEAL), "moss": leaves(LEAF)},
    "ignar": {"hide": molten(CHAR, FIRE), "plate": metal(ramp("120c10 251a20 3e2c33 5e464c 8f6f6c d9a878"), ramp("8a1206 d63a0c ff7a18 ffb52e ffe573")), "fire": flame(FIRE), "horn": horn(ramp("140b0c 2e1c1a 5f3a2c a86a3c f0b464")), "eye": eye(ramp("8a1206 ff7a18 ffe573 fffbd6 ffffff")), "claw": horn(ramp("5a1a08 c2430e ff8b24 ffc766 fff0c0")), "mouth": grin(ramp("8a1206 ff7a18"), ramp("5c4643 a88a78 e8d0b0 fff4d8")), "blade": blade(ramp("120c10 251a20 3e2c33 5e464c"), FIRE), "cloth": cloth(ramp("2a0608 4a0c0c 741612 a02a1a"), FIRE)},
    "krista": {"gown": frosted(ramp("1d5fa8 3a86d0 6cb8ee a6defb d8f4ff ffffff")), "deep": frosted(ramp("0c2350 173c7c 285fae 4a8ad8 86baf4")), "skin": plain(ramp("6f8fb8 9dbbdc c6dcf0 e2effa ffffff"), 0.6), "hair": fringe(ramp("8fb2d8 b8d4ee dcebfa f6fbff ffffff")), "ice": crystal(ICE), "gold": metal(ramp("3a5270 6486a8 9dbcd6 d0e6f6 ffffff"), ramp("0c2350 173c7c 285fae 4a8ad8 86baf4")), "eye": eye(ramp("04325e 0fa0ff 7fdcff e4faff ffffff")), "veil": membrane(ramp("6cb8ee a6defb d8f4ff ffffff"), ICE, ICE)},
    "rotroot": {"bark": bark(ramp("17110c 2a2018 42342a 5c4a3a 7c6650 9c866a"), LEAF), "root": bark(ramp("17110c 2a2018 42342a 5c4a3a 7c6650"), None, VENOM), "wood": bark(ramp("4a3520 7a5a34 a8814c cfa86a e8cc94")), "cap": cap(ramp("3a0b2c 6b1746 a12a5e d2527c f090a8"), VENOM), "gill": plain(ramp("6b5a4a 9a8468 c9b48e e8d9b4"), 0.5), "eye": eye(ramp("0f4a08 6dff2a c1ff8a f4ffe4 ffffff")), "maw": grin(ramp("0f3a08 1f6a0c"), ramp("5a4428 957a48 cdb27a f0dcaa")), "glow": crystal(VENOM), "vine": fringe(LEAF), "leaf": leaves(LEAF)},
    "voltar": {"scale": scales(ramp("0a1026 131f48 1f3678 3157b0 5a8ae0 9cc4ff")), "belly": scales(ramp("5e6f99 8397c2 acbfe2 d0ddf4 eef4ff")), "vein": scales(ramp("0a1026 131f48 1f3678 3157b0 5a8ae0"), ramp("c98a00 ffcf2a ffe86a fff7b8")), "bolt": crystal(BOLT), "horn": horn(ramp("7a5200 c98f0c ffcf2a fff0a0 fffbe0")), "wing": membrane(ramp("0a1026 1b2c74 2b48a8 456fdc 6f9cff"), ramp("0c1430 21398c 4f82ec 8db8ff"), ramp("c98a00 ffcf2a ffe86a fff7b8")), "eye": eye(ramp("5a3c00 ffe14a fff4a8 ffffff ffffff")), "mouth": grin(ramp("1b0a2a 3a1450"), ramp("8397c2 d0ddf4 eef4ff ffffff"))},
}


def aim(wanted, arm):
    """How to turn a weapon in the hand so that it leans `wanted` degrees forward from upright, whatever the arm does.
    An arm turned by `arm` about x points a weapon held upright that far back."""
    return -wanted - arm


def sides(middle=8):
    """(letter, x of that side, sign) for left and right."""
    return ("l", lambda v: v, 1), ("r", lambda v: 2 * middle - v, -1)


def crystals(m, grown, glow=11):
    """(material, x, y, z, width, height, lean back, lean aside) each."""
    for i, (mat, x, y, z, w, h, ax, az) in enumerate(grown):
        with m.bone((ax, "x", (x, y, z)), (az, "z", (x, y, z))):
            m.box(f"crystal{i}{mat}", (x - w / 2, y - 1, z - w / 2), (x + w / 2, y + h, z + w / 2), mat, (45, "y", (x, y, z)), ("down",), glow)
            m.box(f"point{i}{mat}", (x - w * .28, y + h, z - w * .28), (x + w * .28, y + h + w * .55, z + w * .28), mat, (45, "y", (x, y, z)), ("down",), glow)


# ------------------------------------------------------------------ mobs
def shardling(m, pose, t):
    """Осколыш: a geode that got up on six crystal legs."""
    walk, hit = pose == "walk", t if pose == "hit" else .6 if pose == "raise" else 0
    bob = .5 * math.sin(4 * math.pi * t) if walk else 0
    for n, x, g in sides():
        for i, z in enumerate((2.6, 8, 13.4)):
            a, lift = swing(t, ((i + (g < 0)) % 2) / 2, 16) if walk else (0, 0)
            if hit and i == 0:
                a, lift = 26 * hit, 2.6 * hit
            with m.bone(((a + (1 - i) * 27) * g, "y", (x(4.6), 8, z)), shift=(0, lift * 1.3 + bob, 0)):
                m.box(f"thigh{i}", (x(-4), 7.8, z - 1.2), (x(5.4), 10.2, z + 1.2), "rock", (-30 * g, "z", (x(5), 9, z)))
                m.box(f"knee{i}", (x(-4.6), 11.8, z - 1.7), (x(-1.4), 15, z + 1.7), "gem", (20 * g, "z", (x(-3), 13, z)), glow=8)
                m.box(f"shin{i}", (x(-4), .2 - bob, z - .8), (x(-2.2), 13, z + .8), "shin", (-15 * g, "z", (x(-3), 13, z)), glow=6)
    with m.bone((9 * hit, "x", (8, 7, 12)), shift=(0, bob, 0)):
        m.box("body", (3.2, 5.4, 2.4), (12.8, 11, 14.4), "rock"); m.box("belly", (4.6, 4.4, 4), (11.4, 5.6, 12.8), "rock"); m.box("back", (4.4, 10.8, 3.8), (11.6, 12.8, 13), "rock"); m.box("rear", (4.4, 6.4, 14), (11.6, 11.6, 17.2), "rock")
        crystals(m, (("gem", 8, 12.2, 8.4, 4.4, 9, 8, 0), ("gem", 5, 11.6, 6, 2.8, 5.6, -6, 28), ("gem", 11, 11.6, 6.4, 2.6, 6.4, -8, -26), ("gem", 5.6, 11.6, 11.6, 3, 6.6, 24, 22), ("gem", 10.8, 11.6, 11.4, 2.6, 5, 26, -24), ("gem", 8, 11, 15.6, 2.8, 5.8, 46, 0), ("gem", 8, 12, 4, 2.2, 3.8, -24, 4)))
        m.box("face", (4.2, 5.8, .8), (11.8, 10.2, 2.8), "rock")
        m.mirror("eye", (4.9, 7.6, .55), (6.9, 9.3, .95), "eye", glow=15); m.mirror("eye2", (5.5, 9.7, 1.4), (6.7, 10.8, 2.2), "eye", glow=15)
        m.mirror("fang", (5.2, 2.6, .2), (6.6, 6.4, 1.8), "fang", (18 + 30 * hit, "z", (6, 6.4, 1)), glow=8)


def cinderling(m, pose, t):
    """Зольник: a burnt rib cage with a live flame in it, that throws embers."""
    walk, hit, up = pose == "walk", t if pose == "hit" else 0, pose == "raise"
    s, c = math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)
    with m.bone((-8 if walk else 10 if up else -12 * hit, "x", (8, 14, 8)), shift=(0, 2.4 + (1.1 * s if walk else 0), 0)):
        for i, (y, w, h) in enumerate(((-1.4, 2.4, 6.5), (2.6, 3.8, 7.6), (6.4, 5, 7.6))):
            with m.bone((i * 35 + (22 * (s if i % 2 else c) if walk else 0), "y", (8, 0, 8))):
                m.box(f"tail{i}", (8 - w, y, 8), (8 + w, y + h, 8), "fire", glow=15); m.box(f"tailx{i}", (8, y, 8 - w), (8, y + h, 8 + w), "fire", glow=15)
        m.box("pelvis", (5.2, 11, 5.8), (10.8, 13.4, 10.6), "char"); m.box("core", (6, 13, 6.2), (10, 20.4, 10.2), "lava", (45, "y", (8, 0, 8.2)), glow=15)
        for i in range(3):
            y = 13.8 + i * 2.5
            m.mirror(f"ribf{i}", (3.6 - i * .2, y, 3.8), (7 - i * .1, y + 1.5, 5), "char"); m.mirror(f"ribs{i}", (3 - i * .2, y, 4.4), (4.4 - i * .2, y + 1.5, 11.6), "char"); m.box(f"ribb{i}", (3.4, y, 11), (12.6, y + 1.5, 12.2), "char")
        m.box("spine", (6.9, 11, 11.4), (9.1, 21.6, 13), "char"); m.box("yoke", (2.6, 20.8, 4.6), (13.4, 22.8, 12), "char")
        m.mirror("pauldron", (-1.6, 19.4, 4.2), (4, 23.4, 12.4), "char", (-16, "z", (4, 22, 8))); m.mirror("spike", (-1, 22.6, 7.2), (.8, 27, 9), "horn", (24, "z", (0, 23, 8)), glow=5)
        with m.bone((-12 * hit + (6 * s if walk else 0) + (14 if up else 0), "x", (8, 23, 8))):
            m.box("skull", (4, 24, 3.4), (12, 30.6, 11), "skull"); m.box("jaw", (4.8, 21.8, 3.8), (11.2, 23.6, 9), "skull", (-(16 if up else 10 + 10 * hit), "x", (8, 23.8, 9))); m.box("mouth", (5, 23.2, 4), (11, 24.4, 10), "lava", glow=15)
            m.mirror("socket", (4.7, 26, 3.05), (7.3, 28.6, 3.45), "dark"); m.mirror("eye", (5.3, 26.5, 2.85), (6.9, 28.1, 3.2), "eye", glow=15); m.box("nose", (7.3, 24.8, 3.1), (8.7, 26, 3.5), "dark")
            m.mirror("horn1", (2.6, 28, 5.6), (4.4, 32, 7.4), "horn", (30, "z", (4, 28.6, 6.5))); m.mirror("horn2", (1, 30.6, 5.8), (2.4, 35, 7.2), "horn", (4, "z", (2, 31, 6.5)), glow=7)
            for i, (a, h) in enumerate(((0, 8.5), (60, 7), (120, 7))):
                m.box(f"hair{i}", (4.4, 30, 7.6), (11.6, 30 + h, 7.6), "fire", (a + (10 * s if walk else 0), "y", (8, 0, 7.6)), glow=15)
        for n, x, g in sides():
            lift = 138 if up else 74 * hit + 24 + (12 * s * g if walk else 0)
            with m.bone((lift, "x", (x(.6), 20.6, 8)), ((10 if up else 6) * -g, "z", (x(.6), 20.6, 8))):
                m.box("upper", (x(-.8), 13.4, 6.8), (x(1.6), 20.6, 9.2), "char")
                with m.bone((34 if not up else 18, "x", (x(.6), 13.6, 8))):
                    m.box("fore", (x(-1.2), 6.6, 6.6), (x(2), 13.8, 9.4), "char"); m.box("hand", (x(-1.4), 4.6, 6.2), (x(2.2), 7, 9.8), "char")
                    for i in range(3):
                        m.box(f"claw{i}", (x(-1.2 + i * 1.2), 1.6, 6.4), (x(-.4 + i * 1.2), 5, 7.4), "horn", glow=8)
                    m.box("ember", (x(-1.2), 1.4, 6.8), (x(2), 4.6, 10), "lava", (45, "y", (x(.4), 3, 8.4)), glow=15)


def rimeguard(m, pose, t):
    """Стылый страж: a dead knight whom ice has put on its feet again."""
    walk, hit, up = pose == "walk", t if pose == "hit" else 0, pose == "raise"
    (fl, _), (fr, _) = (swing(t, 0, 26), swing(t, .5, 26)) if walk else ((-14 * hit, 0), (12 * hit, 0))
    bob = .4 * math.sin(4 * math.pi * t) if walk else 0
    for (n, x, g), a in zip(sides(), (fl, fr)):
        with m.bone((a, "x", (8, 13, 8))):
            m.box("leg", (x(3.8), 3, 5.8), (x(7.8), 13.4, 10.2), "steel"); m.box("knee", (x(3.6), 6.4, 4.8), (x(8), 9.4, 6.4), "ice", glow=5); m.box("boot", (x(3.4), 0, 4), (x(8), 3.6, 10.6), "frost")
    lean = 12 if up else -16 * hit
    with m.bone((lean, "x", (8, 13, 8)), shift=(0, bob, 0)):
        m.box("skirt", (3, 9, 5), (13, 14.4, 11), "cloth", skip=("up", "down")); m.box("belt", (3.4, 13, 5.2), (12.6, 15, 10.8), "steel")
        m.box("torso", (3.2, 14.8, 5), (12.8, 25.4, 11), "steel"); m.box("plate", (3.8, 17.6, 3.8), (12.2, 24.8, 5.2), "frost"); m.box("heart", (6.6, 19.6, 3), (9.4, 22.4, 4.4), "ice", (45, "z", (8, 21, 3.6)), glow=13)
        m.box("cape", (2.4, 5, 11.4), (13.6, 25.4, 11.4), "cloth", (-5 - (8 if walk else 0), "x", (8, 25, 11))); m.box("ruff", (1.8, 22.6, 4), (14.2, 27, 12.6), "fur", skip=("down",))
        crystals(m, (("ice", 5, 24, 12, 2.4, 6, 36, 14), ("ice", 11, 24, 12, 2.4, 7, 36, -12), ("ice", 8, 23, 12.4, 3, 8.6, 44, 0)), 9)
        with m.bone(((8 if up else -6 * hit), "x", (8, 26, 8))):
            m.box("head", (4.2, 26, 4.2), (11.8, 33.4, 11.8), "steel"); m.box("visor", (4.6, 28.2, 3.9), (11.4, 30.6, 4.4), "dark"); m.mirror("eye", (5, 28.8, 3.65), (7, 30.2, 4), "eye", glow=15); m.box("crest", (7.2, 32.8, 3.6), (8.8, 35.4, 12.4), "ice", glow=7); m.box("chin", (5, 25.4, 3.6), (11, 27.8, 5), "frost")
            m.mirror("horn1", (1.4, 30.4, 6.6), (4.4, 32.8, 9), "ice", (-16, "z", (4.4, 31.6, 7.8)), glow=8); m.mirror("horn2", (-.4, 31.4, 6.9), (1.8, 38, 8.7), "ice", (12, "z", (1, 32, 7.8)), glow=9)
        for n, x, g in sides():
            right = g < 0
            a = (158 if up else 84 * hit + 16) if right else (56 if up else 34 - 30 * hit)
            a += (14 * math.sin(2 * math.pi * t) * g) if walk else 0
            with m.bone((a, "x", (x(1), 23.6, 8)), (-7 * g, "z", (x(1), 23.6, 8))):
                m.box("arm", (x(-.8), 13, 6.2), (x(2.8), 24.4, 9.8), "steel"); m.box("glove", (x(-1.2), 11.6, 5.8), (x(3.2), 15.4, 10.2), "frost")
                m.box("pad", (x(-2.6), 21, 4.8), (x(3.2), 26.2, 11.2), "steel"); m.box("padice", (x(-3.4), 24.6, 5.8), (x(2), 27.4, 10.2), "ice", (14 * g, "z", (x(0), 25, 8)), glow=7)
                if right:
                    with m.bone((aim(-58 if up else 112 * hit if hit else 66 + 6 * bob, lean + a), "x", (x(1), 13, 8))):
                        m.box("hilt", (x(.3), 6.6, 7.3), (x(1.7), 16, 8.7), "cloth"); m.box("guard", (x(-2.4), 15.6, 6.8), (x(4.4), 17.4, 9.2), "steel"); m.box("blade", (x(-1.4), 17.2, 7.5), (x(3.4), 38, 8.5), "blade", glow=9); m.box("tip", (x(-.4), 38, 7.6), (x(2.4), 41.4, 8.4), "blade", glow=9)
                else:
                    m.box("shield", (x(-4.4), 8, 4), (x(6.4), 19, 5.4), "frost", (-(lean + a), "x", (x(1), 13, 5))); m.box("boss", (x(-1), 11.6, 2.6), (x(3), 15.4, 4.6), "ice", (-(lean + a), "x", (x(1), 13, 5)), glow=10)


def rotling(m, pose, t):
    """Гниляк: a rotten stump under a poisonous toadstool."""
    walk, hit, up = pose == "walk", t if pose == "hit" else 0, pose == "raise"
    roll = 5 * math.sin(2 * math.pi * t) if walk else 0
    for i, (px, pz, yaw) in enumerate(((3.6, 3.6, 40), (12.4, 3.6, -40), (3.6, 12.4, 140), (12.4, 12.4, -140))):
        a, lift = swing(t, (i in (1, 2)) / 2, 20) if walk else (0, 0)
        with m.bone((yaw, "y", (px, 0, pz)), (a, "x", (px, 5, pz)), shift=(0, lift * .9, 0)):
            m.box(f"root{i}", (px - 1.7, 1.2, pz - 2.4), (px + 1.7, 6.6, pz + 1.6), "root", (20, "x", (px, 5, pz))); m.box(f"toe{i}", (px - 1.3, 0, pz - 6), (px + 1.3, 2.2, pz - 1), "root")
    with m.bone((roll, "z", (8, 3, 8)), (10 if up else -15 * hit, "x", (8, 4, 8))):
        m.box("body", (2.4, 3.4, 2.6), (13.6, 14.4, 13.4), "bark"); m.box("bulge", (3.4, 4, 1.4), (12.6, 9, 3), "bark"); m.box("mouth", (4, 5, .95), (12, 9, 1.45), "mouth"); m.box("brow", (3, 11.6, 1.6), (13, 13.4, 3.2), "root")
        m.mirror("eye", (4, 9.8, 2.2), (6.6, 11.6, 2.65), "eye", glow=15); m.box("neck", (3.6, 14, 3.8), (12.4, 17, 12.2), "gill")
        with m.bone((6 if walk else 0, "z", (8, 16, 8)), (9 if not up else 20, "x", (8, 16, 8))):
            m.box("cap1", (-4, 16.4, -4), (20, 20.6, 20), "cap", glow=3); m.box("cap2", (-1.4, 20.4, -1.4), (17.4, 24, 17.4), "cap", glow=3); m.box("cap3", (3, 23.8, 3), (13, 26.4, 13), "cap", glow=3)
            for i in range(4):
                with m.bone((90 * i, "y", (8, 0, 8))):
                    m.box("rim", (-3.4, 14.6, -4.4), (19.4, 17, -3.2), "cap", glow=3); m.box(f"drip{i % 2}", (1, 11, -3.6), (15, 16, -3.6), "vine")
            m.box("bud", (12.6, 23.6, 1), (17, 27.4, 5.4), "cap", (14, "z", (14, 24, 3)), glow=4)
        for n, x, g in sides():
            with m.bone((130 if up else 80 * hit + 16 + (14 * math.sin(2 * math.pi * t) * g if walk else 0), "x", (x(1.6), 11.4, 7)), (-24 * g, "z", (x(1.6), 11.4, 7))):
                m.box("arm", (x(-.2), 3.6, 5.8), (x(2.4), 12.2, 8.2), "root"); m.box("fist", (x(-1), 1, 5), (x(3.2), 4.4, 9), "bark")
                for i in range(3):
                    m.box(f"thorn{i}", (x(-.8 + i * 1.4), -1.6, 5.2), (x(.2 + i * 1.4), 1.6, 6.2), "root")


def voltwisp(m, pose, t):
    """Искровик: a bit of a thunderstorm held together by copper plates."""
    turn = 90 * t if pose == "walk" else 0
    wide = 3.4 if pose == "raise" else -1.6 * t if pose == "hit" else 0
    s = math.sin(2 * math.pi * t) if pose == "walk" else 0
    with m.bone(shift=(0, 17 + .9 * s, 0)):
        with m.bone((turn, "y", (8, 0, 8))):
            m.box("core", (4.8, -3.2, 4.8), (11.2, 3.2, 11.2), "core", (45, "x", (8, 0, 8)), glow=15); m.box("core2", (5.2, -2.8, 5.2), (10.8, 2.8, 10.8), "bolt", (45, "z", (8, 0, 8)), glow=15)
        m.mirror("eye", (5.2, .4, 2.6), (7.2, 2.2, 3), "eye", glow=15)
        for k in range(4):
            with m.bone((90 * k + turn, "y", (8, 0, 8)), (-8 - wide * 2, "x", (8, 0, 0))):
                m.box("plate", (3.8, -4.6, -2.6 - wide), (12.2, 5, -1.2 - wide), "plate"); m.box("plateb", (5.2, -7.4, -2.2 - wide), (10.8, -4.4, -1.2 - wide), "patina"); m.box("stud", (6.8, 4.8, -2.6 - wide), (9.2, 8, -1.2 - wide), "patina")
            with m.bone((90 * k + 45 - turn, "y", (8, 0, 8))):
                m.box("shard", (6.9, 5 + wide, 1), (9.1, 12 + wide, 3.2), "bolt", (22, "x", (8, 6, 2)), glow=13); m.box("shardb", (7.1, -13 - wide, 2), (8.9, -6 - wide, 3.8), "bolt", (-22, "x", (8, -7, 3)), glow=13)
        for k in range(2):
            m.box(f"arc{k}", (1, -10, 8), (15, 10, 8), "core2" if False else "bolt", (90 * k + turn * 2, "y", (8, 0, 8)), ("up", "down"), glow=15, tex="arc") if False else None
        m.box("crown", (6.6, 9.6 + wide, 6.6), (9.4, 14 + wide, 9.4), "core", (45 - turn, "y", (8, 0, 8)), glow=15); m.box("sting", (7, -15.6 - wide, 7), (9, -9 - wide, 9), "core", (45 - turn, "y", (8, 0, 8)), glow=15)


# ------------------------------------------------------------------ bosses
def gromm(m, pose, t):
    """Громм, каменный титан: a mountain that woke up, with a hammer for a hand."""
    walk, hit, up, cast, fall = pose == "walk", t if pose == "hit" else 0, pose == "raise", pose == "cast", pose == "fall"
    s = math.sin(2 * math.pi * t) if walk else 0
    legs = (swing(t, 0, 20), swing(t, .5, 20)) if walk else ((0, 0), (0, 0))
    for (n, x, g), (a, lift) in zip(sides(), legs):
        if fall:
            with m.bone(shift=(0, 0, 0)):
                m.box("foot", (x(-5), 0, 12), (x(6.4), 6, 26), "rock"); m.box("shin", (x(-4), 0, 0), (x(5.4), 8, 16), "bare"); m.box("thigh", (x(-3.4), 6, -2), (x(5), 14, 10), "rock")
            continue
        with m.bone((a, "x", (x(1), 20, 8)), shift=(0, lift * 1.6, 0)):
            m.box("foot", (x(-5.6), 0, -1.6), (x(6.4), 6, 15.6), "rock"); m.box("shin", (x(-4), 5, 2), (x(5.4), 14, 14), "bare"); m.box("thigh", (x(-3.4), 12.6, 3), (x(5), 22, 13.4), "rock"); m.box("greave", (x(-4.8), 7, .4), (x(6), 13, 2.6), "rune", glow=5)
    drop = -9 if fall else 0
    lean = -26 if fall else 10 if up else -8 if cast else -24 * hit - 3
    with m.bone((3.4 * s, "z", (8, 20, 8)), (lean, "x", (8, 22, 8)), shift=(0, drop + (.7 * math.sin(4 * math.pi * t) if walk else 0), 0)):
        m.box("hips", (-3, 19, 2), (19, 27, 14.6), "bare"); m.box("belt", (-3.8, 23.4, 1), (19.8, 27, 15.4), "gold"); m.box("waist", (-1, 26, 3), (17, 33, 14), "rock")
        m.box("chest", (-9.6, 31.6, .6), (25.6, 48.6, 17), "rock"); m.box("back", (-6, 34, 16), (22, 48, 21), "bare"); m.mirror("pecs", (-7.6, 34.4, -2.6), (3, 45, 1.4), "rune", (-5, "y", (3, 40, 0)), glow=5); m.box("sternum", (3, 43.6, -2.4), (13, 48.6, 1), "bare"); m.box("ribs", (2, 31, -1.6), (14, 35, 1.4), "bare")
        m.box("core", (3.4, 35, -3.6), (12.6, 44.2, 2.4), "gem", (45, "z", (8, 39.6, 0)), glow=15); m.box("corein", (5.6, 37.2, -4.6), (10.4, 42, 0), "amber", (45, "z", (8, 39.6, 0)), glow=15)
        m.mirror("mossy", (-10.6, 47.4, 1.6), (1.6, 50.2, 15.6), "moss")
        crystals(m, (("gem", 1, 46, 19, 6, 15, 34, 20), ("gem", 13, 47, 19, 5, 18, 32, -14), ("amber", 7, 46, 21, 5.4, 13, 48, 2), ("gem", 20, 44, 18, 4, 10, 36, -34), ("gem", -4, 44, 18, 4, 10, 36, 34)), 12)
        with m.bone(((-30 if fall else 14 if up or cast else -10 * hit), "x", (8, 48, 2)), (3 * s, "y", (8, 48, 2))):
            m.box("head", (1.6, 47, -8), (14.4, 58, 5), "bare"); m.box("brow", (.6, 55, -10), (15.4, 59.4, 1), "rock"); m.box("jaw", (2.4, 44.4, -9.6), (13.6, 49, 1), "rock", (-14 if cast or up else 0, "x", (8, 48, 1)))
            m.mirror("eye", (3, 51.6, -8.5), (6.6, 54.4, -7.8), "eye", glow=15); m.box("nose", (6.8, 48.6, -9.4), (9.2, 53.6, -7.6), "rock"); m.mirror("cheek", (-.2, 47, -5), (2, 53, 3), "rock"); m.box("crownband", (.4, 58.6, -8.4), (15.6, 61, 3), "gold")
            crystals(m, (("amber", 8, 60, -4, 3.4, 5.4, -8, 0), ("gem", 3.4, 60, -3, 2.6, 4, 0, 14), ("gem", 12.6, 60, -3, 2.6, 4, 0, -14)), 13)
        for n, x, g in sides():
            left = g > 0
            a = 160 if up else 92 * hit + (22 * s * g) + (0 if not cast else (100 if left else 24)) + (30 if fall else 4)
            with m.bone((a, "x", (x(-15), 44, 8)), (-(10 if not up else 4) * g, "z", (x(-15), 44, 8))):
                m.box("shoulder", (x(-22.6), 37, -.6), (x(-8), 53, 17), "rock"); m.box("shplate", (x(-24), 47, 1), (x(-9), 54.6, 15.4), "rune", (8 * g, "z", (x(-16), 50, 8)), glow=5); m.box("shmoss", (x(-23), 53.8, 2), (x(-10), 56, 14), "moss", (8 * g, "z", (x(-16), 50, 8)))
                m.box("upper", (x(-20), 26, 3), (x(-11), 39, 13), "bare")
                with m.bone((24 if not up else 10, "x", (x(-15.5), 27, 8))):
                    m.box("elbow", (x(-21.4), 23, 1.6), (x(-9.6), 29, 14), "gold")
                    if left:
                        m.box("fore", (x(-23), 8, 0), (x(-8.6), 24, 15.4), "rock"); m.box("bracer", (x(-24), 12, -1), (x(-7.6), 18, 16.4), "rune", glow=5); m.box("fist", (x(-23.6), -2, -1), (x(-8), 9, 15), "bare")
                        for i in range(3):
                            m.box(f"knuckle{i}", (x(-22.6 + i * 5), -3.6, .4), (x(-19 + i * 5), 0, 4), "gem", glow=11)
                    else:
                        m.box("fore2", (x(-21), 14, 2), (x(-10.6), 24, 13.4), "rock"); m.box("shaft", (x(-18.4), 10, 4.8), (x(-13), 15, 10.8), "steel")
                        with m.bone(((-(lean + a + 24) if not up and not hit else 8 if up else -16 * (1 - hit)), "x", (x(-15.6), 12, 8))):
                            m.box("hammer", (x(-24.6), 0, -9), (x(-6.6), 12.4, 23), "bare"); m.box("band1", (x(-25.4), -.8, -5), (x(-5.8), 13.2, -1), "gold"); m.box("band2", (x(-25.4), -.8, 15), (x(-5.8), 13.2, 19), "gold"); m.box("band3", (x(-25), -.4, 4), (x(-6.2), 12.8, 10), "rune", glow=5)
                            m.box("head1", (x(-22), 1.8, -13.6), (x(-9.2), 10.6, -9), "gem", glow=12); m.box("head2", (x(-22), 1.8, 23), (x(-9.2), 10.6, 27.4), "gem", glow=12)


def ignar(m, pose, t):
    """Игнар, пепельный владыка: a horned demon in a cloak of fire with a burning sword."""
    walk, hit, up, cast, fall = pose == "walk", t if pose == "hit" else 0, pose == "raise", pose == "cast", pose == "fall"
    s = math.sin(2 * math.pi * t) if walk else 0
    legs = (swing(t, 0, 28), swing(t, .5, 28)) if walk else ((-16 * hit, 0), (16 * hit, 0)) if not fall else ((-70, 0), (10, 0))
    drop = -12 if fall else 0
    for (n, x, g), (a, lift) in zip(sides(), legs):
        with m.bone((a, "x", (x(2.6), 24 + drop, 9)), shift=(0, lift * 1.4 + (0 if not fall else -6 if g < 0 else 0), 0)):
            dy = drop
            m.box("thigh", (x(-2.4), 14 + dy, 4), (x(6.4), 26 + dy, 14), "hide", (16, "x", (x(2), 24 + dy, 9))); m.box("thplate", (x(-3.6), 17 + dy, 2.6), (x(2), 26 + dy, 13), "plate", (16, "x", (x(2), 24 + dy, 9)))
            m.box("shin", (x(-1.2), 3.6 + dy, 4.4), (x(5), 16.8 + dy, 10.6), "hide", (-24, "x", (x(2), 15 + dy, 7))); m.box("foot", (x(-2), dy, 2.6), (x(5.8), 5.4 + dy, 15), "hide")
            for i in range(3):
                m.box(f"toe{i}", (x(-1.8 + i * 2.7), dy, -1.6), (x(.2 + i * 2.7), 3 + dy, 3), "claw", glow=8)
    lean = -24 if fall else 12 if up else 6 if cast else -18 * hit - 4
    with m.bone((lean, "x", (8, 25, 9)), (3 * s, "y", (8, 25, 9)), shift=(0, drop + (.6 * math.sin(4 * math.pi * t) if walk else 0), 0)):
        m.box("waist", (1.4, 23, 4.4), (14.6, 31, 13.4), "hide"); m.box("belt", (.4, 23.4, 3.6), (15.6, 27, 14.2), "plate"); m.box("loin", (3.4, 11, 3), (12.6, 24, 3), "cloth"); m.box("loinb", (3, 10, 14.4), (13, 24, 14.4), "cloth")
        m.box("chest", (-4.6, 30, 1.6), (20.6, 45, 15.4), "hide"); m.mirror("pec", (-3.4, 35.6, -.4), (7, 44, 2.4), "plate", (-6, "y", (7, 40, 1))); m.box("heart", (5.4, 34, -1), (10.6, 39.2, 3), "claw", (45, "z", (8, 36.6, 0)), glow=15); m.box("neck", (3, 43.6, 2), (13, 48, 13), "hide")
        for i, (w, h, z, a) in enumerate(((13, 34, 16.4, 14), (17, 28, 17.6, 22), (10, 24, 18.6, 30))):  # the cloak of fire
            sway = 4 * math.sin(2 * math.pi * (t + i / 3)) if walk else 0
            m.box(f"cloak{i}", (8 - w, 44 - h, z), (8 + w, 46, z), "fire", (-a - sway, "x", (8, 45, z)), glow=15)
        tail = 14 * s
        with m.bone((tail, "y", (8, 26, 14)), (42, "x", (8, 26, 14))):
            m.box("tail1", (5.6, 22, 13), (10.4, 27, 24), "hide")
            with m.bone((tail, "y", (8, 24, 24)), (-22, "x", (8, 24, 24))):
                m.box("tail2", (6.2, 22.6, 23), (9.8, 26, 33), "hide"); m.box("tailfire", (4, 19, 33), (12, 29, 33), "fire", (90, "x", (8, 24, 33)), glow=15); m.box("barb", (5.8, 22, 32), (10.2, 26.6, 37), "claw", glow=10)
        with m.bone(((-26 if fall else 16 if cast or up else -8 * hit), "x", (8, 47, 5)), (-3 * s, "y", (8, 47, 5))):
            m.box("head", (2.6, 46.6, -3.4), (13.4, 56.4, 8), "hide"); m.box("snout", (4, 46.4, -8), (12, 51.6, -3), "hide"); m.box("jaw", (4.4, 43.4, -7.4), (11.6, 46.6, 2), "hide", (-22 if cast or up else -6, "x", (8, 46.6, 2))); m.box("mouth", (4.6, 45.6, -7.6), (11.4, 47.6, -3), "mouth", glow=12)
            m.box("brow", (1.8, 53.4, -4.6), (14.2, 57, 2), "plate"); m.mirror("eye", (3.6, 51.8, -3.9), (6.8, 54, -3.2), "eye", glow=15); m.box("nose", (6, 50.4, -8.8), (10, 52.4, -7), "claw")
            m.mirror("horn1", (-3.4, 53, 0), (3, 57.6, 5), "horn", (-10, "z", (3, 55, 2))); m.mirror("horn2", (-7.4, 54.6, .4), (-2.8, 63, 4.6), "horn", (14, "z", (-4, 56, 2))); m.mirror("horn3", (-7.6, 62, -2.6), (-4, 65.4, 3.4), "horn", (20, "x", (-5, 63, 3)), glow=5); m.mirror("horn4", (-7.2, 62.6, -8), (-4.6, 65, -2), "horn", (28, "x", (-5, 64, -2)), glow=9)
            for i, z in enumerate((-1, 3, 7)):
                m.box(f"mane{i}", (1, 54, z), (15, 66 - i * 2, z), "fire", (12 + 14 * i, "x", (8, 55, z)), glow=15)
        for n, x, g in sides():
            right = g < 0
            a = (150 if up else 76 * hit + 20 + 20 * s * g + (20 if cast else 0)) if right else (70 if up else 14 - 30 * hit + 20 * s * g + (96 if cast else 0) + (20 if fall else 0))
            with m.bone((a, "x", (x(-7.6), 41, 8)), (-(12 if not up else 4) * g, "z", (x(-7.6), 41, 8))):
                m.box("pad", (x(-13), 37, 1.6), (x(-2.4), 47, 14.6), "plate"); m.box("padspike1", (x(-12.4), 45, 6), (x(-9), 53, 9.4), "horn", (26 * g, "z", (x(-10), 46, 8)), glow=5); m.box("padspike2", (x(-7.6), 46, 6.4), (x(-5), 52, 9), "horn", (8 * g, "z", (x(-6), 46, 8)), glow=5)
                m.box("upper", (x(-11), 26, 4), (x(-4), 38.6, 12), "hide")
                with m.bone((30 if not up else 12, "x", (x(-7.6), 27, 8))):
                    m.box("fore", (x(-11.6), 13, 3.4), (x(-3.4), 27.6, 12.6), "hide"); m.box("bracer", (x(-12.4), 16, 2.4), (x(-2.6), 24, 13.6), "plate"); m.box("hand", (x(-11.4), 8, 3.4), (x(-3.6), 14, 12.4), "hide")
                    if right:
                        with m.bone((aim(-62 if up else 100 * hit if hit else 128 if fall else 62 if cast else 46 + 5 * s, lean + a + (30 if not up else 12)), "x", (x(-7.6), 11, 8))):
                            m.box("hilt", (x(-8.8), 2, 6.8), (x(-6.4), 17, 9.2), "cloth"); m.box("guard", (x(-15), 16, 5.4), (x(-.2), 20, 10.6), "plate"); m.box("gemguard", (x(-9.6), 15.6, 4.6), (x(-5.6), 20.4, 11.4), "claw", glow=12)
                            m.box("blade", (x(-11.4), 19.6, 7), (x(-3.8), 46, 9), "blade", glow=7); m.box("blade2", (x(-9.8), 46, 7.2), (x(-5.4), 52, 8.8), "blade", glow=7); m.box("bladefire", (x(-15.4), 18, 8), (x(.2), 57, 8), "fire", glow=15); m.box("bladefirex", (x(-7.6), 20, 3), (x(-7.6), 54, 13), "fire", glow=15)
                    else:
                        for i in range(4):
                            m.box(f"claw{i}", (x(-11.2 + i * 2), 3.4, 3.6), (x(-9.8 + i * 2), 8.6, 5.6), "claw", glow=8)
                        if cast or up:
                            m.box("fireball", (x(-11.6), -3, 4), (x(-3.6), 5, 12), "claw", (45, "y", (x(-7.6), 0, 8)), glow=15); m.box("fireballx", (x(-15.6), -8, 8), (x(.4), 12, 8), "fire", (45, "y", (x(-7.6), 0, 8)), glow=15)


def krista(m, pose, t):
    """Криста, ледяная королева: a gown of ice panes, a crown of icicles and six blades of ice behind her back."""
    walk, hit, up, cast, fall = pose == "walk", t if pose == "hit" else 0, pose == "raise", pose == "cast", pose == "fall"
    s, c = (math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)) if walk else (0, 0)
    rise = -4 if fall else 3 + 1.2 * s
    with m.bone((-9 if walk else 0, "x", (8, 24, 8)), shift=(0, rise, 0)):
        for ring, (y, h, r, w, tilt, n, mat) in enumerate(((0, 14, 13.6, 11.6, 24, 8, "gown"), (9, 11, 9.4, 8.2, 20, 8, "deep"), (17, 9, 6.6, 6, 12, 8, "gown"))):
            for k in range(n):
                sway = 3 * math.sin(2 * math.pi * (t + k / n)) if walk else 0
                with m.bone((360 / n * (k + .5 * (ring % 2)), "y", (8, 0, 8)), (tilt + sway, "x", (8, y + h, 8 - r * .62))):
                    m.box(f"pane{ring}_{k % 4}", (8 - w / 2, y - (k % 2) * 2, 8 - r * .62 - 1), (8 + w / 2, y + h, 8 - r * .62 + .4), mat, glow=3)
        m.box("under", (3.6, 4, 3.6), (12.4, 24, 12.4), "deep")
        bow = -20 if fall else 8 if up else 5 if cast else -12 * hit
        with m.bone((bow, "x", (8, 25, 8))):
            m.box("waist", (4.6, 24, 5), (11.4, 30, 11), "deep"); m.box("corset", (3.6, 29, 4), (12.4, 38, 12), "gown", glow=3); m.box("gem", (6.6, 32.4, 2.8), (9.4, 35.2, 4.6), "ice", (45, "z", (8, 33.8, 4)), glow=15); m.box("bodice", (4, 35, 3.2), (12, 38.6, 5), "gold"); m.box("belt", (4, 27.4, 4.2), (12, 29.6, 11.8), "gold")
            m.box("neck", (6.4, 38, 6.4), (9.6, 42, 9.6), "skin"); m.box("cape", (-1, 6, 12.8), (17, 39, 12.8), "veil", (-9 - 6 * abs(c), "x", (8, 38, 12)))
            for i, a in enumerate((-66, -44, -22, 0, 22, 44, 66)):  # the collar behind her head
                m.box(f"collar{abs(i - 3)}", (6.6, 40, 11.4), (9.4, 53 - abs(i - 3) * 1.6, 12.6), "ice", (a, "z", (8, 38, 12)), glow=9)
            for i, (a, y, l) in enumerate(((118, 36, 25), (92, 32, 23), (66, 28, 19))):  # blades like wings
                spread = 10 if up or cast else 4 * s
                for n, x, g in sides():
                    with m.bone(((a + spread) * g, "z", (x(4), y, 15)), (18 * g, "y", (x(4), y, 15))):
                        m.box(f"wing{i}", (x(2.4), y + 6, 14.2), (x(5.6), y + 6 + l * .8, 15.6), "ice", glow=10); m.box(f"wingtip{i}", (x(3.2), y + 6 + l * .8, 14.4), (x(4.8), y + 6 + l, 15.4), "ice", glow=10); m.box(f"wingroot{i}", (x(3), y + 2.6, 14.4), (x(5), y + 6, 15.4), "gold")
            with m.bone(((-22 if fall else 10 if up or cast else -6 * hit), "x", (8, 41, 8)), (4 * c, "y", (8, 41, 8))):
                m.box("head", (4.2, 41, 4.2), (11.8, 49.4, 11.8), "skin"); m.mirror("eye", (4.9, 44.4, 3.85), (7.2, 46, 4.25), "eye", glow=15); m.box("lips", (6.8, 42.2, 3.95), (9.2, 43, 4.25), "deep"); m.box("mask", (4, 46.4, 3.7), (12, 48.2, 4.4), "gold")
                m.box("hairtop", (3.6, 47.4, 4.4), (12.4, 50.4, 12.8), "hair", skip=("down",)); m.mirror("hairside", (3, 37, 4.8), (4.4, 49, 12.4), "hair"); m.box("hairback", (3.4, 27, 12.2), (12.6, 50, 13.6), "hair", (5 * c, "x", (8, 49, 12)))
                m.box("crownband", (3, 49, 3.2), (13, 51.6, 13), "gold")
                for i, (x0, h, z0) in enumerate(((8, 11, 3.8), (4.9, 7.6, 4), (11.1, 7.6, 4), (3.6, 5.6, 7.6), (12.4, 5.6, 7.6), (6.2, 5, 3.8), (9.8, 5, 3.8))):
                    m.box(f"spire{i // 2}", (x0 - 1, 51, z0 - 1), (x0 + 1, 51 + h, z0 + 1), "ice", ((8 - x0) * 3, "z", (x0, 51, z0)), glow=12)
            for n, x, g in sides():
                right = g < 0
                a = (146 if up else 56 * hit + 34 + (16 if cast else 0)) if right else (140 if up else 30 * hit + 18 + (76 if cast else 0))
                with m.bone((a + 6 * c * g, "x", (x(2.6), 36.6, 8)), (-(14 if not up else 22) * g, "z", (x(2.6), 36.6, 8))):
                    m.box("pad", (x(-.4), 34.6, 5), (x(4.6), 39.4, 11), "gold"); m.box("padice", (x(-1.8), 37, 6.6), (x(1), 45, 9.4), "ice", (30 * g, "z", (x(0), 38, 8)), glow=9)
                    m.box("arm", (x(1.2), 25, 6.6), (x(3.8), 36, 9.4), "skin")
                    with m.bone((24, "x", (x(2.6), 26, 8))):
                        m.box("sleeve", (x(-.2), 14, 5), (x(5.4), 26, 11), "gown", skip=("down",), glow=3); m.box("hand", (x(1.4), 11.4, 6.8), (x(3.8), 15, 9.2), "skin")
                        if right:
                            with m.bone((aim(-34 if up else 74 * hit if hit else 26 if cast else 40 if fall else 6 + 4 * s, (-9 if walk else 0) + bow + a + 6 * c * g + 24), "x", (x(2.6), 12.6, 8)), ((14 if not up else 22) * g, "z", (x(2.6), 12.6, 8))):
                                m.box("staff", (x(1.9), -7, 7.3), (x(3.3), 36, 8.7), "gold"); m.box("orb", (x(.4), 36.6, 5.8), (x(4.8), 41, 10.2), "ice", (45, "z", (x(2.6), 38.8, 8)), glow=15)
                                for i in range(6):
                                    with m.bone((60 * i, "z", (x(2.6), 38.8, 8))):
                                        m.box("ray", (x(2), 42, 7.4), (x(3.2), 49, 8.6), "ice", glow=13); m.box("rayb", (x(.4), 44.6, 7.6), (x(4.8), 45.8, 8.4), "ice", glow=13)
                        elif cast or up:
                            m.box("frostball", (x(-.4), 3, 5), (x(5.6), 9, 11), "ice", (45, "y", (x(2.6), 6, 8)), glow=15)


def rotroot(m, pose, t):
    """Гнилокорень: a rotten tree that walks on its roots and wants to eat."""
    walk, hit, up, cast, fall = pose == "walk", t if pose == "hit" else 0, pose == "raise", pose == "cast", pose == "fall"
    s = math.sin(2 * math.pi * t) if walk else 0
    drop = -8 if fall else 0
    for i in range(6):
        a, lift = swing(t, (i % 2) / 2, 15) if walk else (0, 0)
        with m.bone((60 * i + 30 + a, "y", (8, 0, 8)), shift=(0, lift * 2.4, 0)):
            flat = 26 if fall else 0
            m.box(f"root{i % 3}", (3.6, 9 + drop * .6, -11), (12.4, 18 + drop * .6, 3), "bark", (24 - flat * .7, "x", (8, 16 + drop * .6, 2))); m.box(f"shin{i % 3}", (4.6, .4, -18), (11.4, 14 + drop, -11), "root", (-16, "x", (8, 12, -13)), glow=2); m.box(f"toe{i % 3}", (5, 0, -25), (11, 4, -14), "bark"); m.box("toeb", (6.4, 0, -29), (9.6, 2.4, -24), "root")
    with m.bone((3 * s, "z", (8, 12, 8)), (-20 if fall else 12 if up else 8 if cast else -20 * hit, "x", (8, 14, 8)), shift=(0, drop + (.8 * math.sin(4 * math.pi * t) if walk else 0), 0)):
        for i, (r, y, h) in enumerate(((13.6, 12, 15), (12.4, 26, 14), (13.2, 39, 6))):
            for k in range(2):
                m.box(f"trunk{i}{k}", (8 - r * .93, y, 8 - r * .93), (8 + r * .93, y + h, 8 + r * .93), "bark", (45 * k + 0.01, "y", (8, 0, 8)))
        m.box("hollow", (-1.4, 44.6, -1.4), (17.4, 45.4, 17.4), "wood")
        for k in range(8):  # the broken rim
            h = (9, 5, 12, 4, 8, 14, 6, 10)[k]
            m.box(f"rim{k % 4}", (3.4, 43, -5), (12.6, 45 + h, -2.4), "bark", (45 * k, "y", (8, 0, 8)))
        # the face
        gape = 14 if up or cast else 10 * hit
        m.box("maw", (-1, 17, -6.6), (17, 28, -5), "maw", glow=6); m.box("lip", (-3, 27.6, -9), (19, 31.4, -4), "root", (gape * .4, "x", (8, 29, -5))); m.box("chin", (-2, 12.4, -9.4), (18, 17.6, -4), "root", (-gape, "x", (8, 15, -4)))
        for i, x0 in enumerate((0, 4, 8, 12, 16)):
            m.box(f"tooth{i % 2}", (x0 - 1.2, 23.4 + (i % 2), -8.6), (x0 + 1.2, 28.4, -6.8), "wood", (gape * .4, "x", (8, 29, -5))); m.box(f"toothb{i % 2}", (x0 + .6, 16.6, -9), (x0 + 3, 21 - (i % 2), -7.2), "wood", (-gape, "x", (8, 15, -4)))
        m.mirror("eye", (-1.6, 32, -5.8), (5, 37, -4.6), "eye", (-14, "z", (2, 34, -5)), glow=15); m.mirror("lid", (-3, 36, -7), (6, 38.6, -4.4), "root", (-18, "z", (2, 36, -5))); m.box("eye3", (6.6, 38.4, -5.2), (9.4, 41, -4), "eye", glow=15)
        # what grows on it
        for i, (x0, y, z0, r, a) in enumerate(((21, 32, 4, 6, -16), (22, 24, 12, 5, -12), (-5.4, 38, 12, 6, 14), (-6, 20, 14, 4.6, 12), (14, 47, 14, 5, -6))):
            with m.bone((a, "z", (x0, y, z0))):
                m.box(f"stem{i}", (x0 - 1.6, y - 3, z0 - 1.6), (x0 + 1.6, y + 2, z0 + 1.6), "gill"); m.box(f"cap{i}", (x0 - r, y + 1.6, z0 - r), (x0 + r, y + 4.4, z0 + r), "cap", glow=4); m.box(f"capt{i}", (x0 - r * .6, y + 4.2, z0 - r * .6), (x0 + r * .6, y + 6.4, z0 + r * .6), "cap", glow=4)
        for k in range(4):
            m.box(f"vines{k % 2}", (-3, 26, -6), (19, 44, -6), "vine", (90 * k + 45, "y", (8, 0, 8)))
        for n, x, g in sides():  # dead branches like horns
            with m.bone((26 * g, "z", (x(0), 44, 8)), (-10, "x", (x(0), 44, 8))):
                m.box("branch1", (x(-2), 43, 6), (x(2), 57, 10), "root", glow=2); m.box("branch2", (x(-1.4), 55, 6.6), (x(1.4), 66, 9.4), "bark", (-26 * g, "z", (x(0), 56, 8))); m.box("branch3", (x(-9), 52, 6.8), (x(-1), 54.6, 9.2), "bark", (-24 * g, "z", (x(-1), 53, 8))); m.box("twig", (x(2), 60, 7), (x(3.6), 67, 8.8), "root", (20 * g, "z", (x(2), 60, 8))); 
                for i, (dx, y, z0, r) in enumerate(((0, 65, 8, 4.6), (-4, 62.4, 5, 3.4), (3.6, 63, 11.4, 3.2), (-9, 53, 8, 3.4), (3, 67, 6, 2.8))):
                    m.box(f"tuft{i}", (x(dx - r), y - r * .7, z0 - r), (x(dx + r), y + r * .7, z0 + r), "leaf", (-26 * g + 9 * i, "z", (x(0), 56, 8)) if i != 3 else None)
        for n, x, g in sides():  # arms
            a = 146 if up else 78 * hit + 26 + 20 * s * g + (56 if cast else 0) + (14 if fall else 0)
            with m.bone((a, "x", (x(-5), 34, 6)), (-(24 if not up else 14) * g, "z", (x(-5), 34, 6))):
                m.box("upper", (x(-9), 18, 2.4), (x(-2), 36, 9.6), "bark")
                with m.bone((38 if not up else 14, "x", (x(-5.4), 19, 6))):
                    m.box("fore", (x(-9.6), 3, 1.8), (x(-1.4), 20, 10), "root", glow=2); m.box("wrist", (x(-10.6), 1, .8), (x(-.6), 6.4, 11), "bark")
                    for i, (dx, l) in enumerate(((-9.4, 12), (-6.4, 15), (-3.4, 12))):
                        m.box(f"finger{i % 2}", (x(dx - .6), 1.6 - l * .6, 1.4), (x(dx + 1.8), 2.6, 3.8), "bark", (-14, "x", (x(dx), 2, 2.6))); m.box(f"nail{i % 2}", (x(dx - .2), 1.6 - l, .4), (x(dx + 1.4), 2.2 - l * .55, 2), "glow", (-14, "x", (x(dx), 2, 2.6)), glow=9)
                    m.box("thumb", (x(-9), -4, 9), (x(-6.6), 3, 11.4), "bark", (16, "x", (x(-8), 2, 10)))


def voltar(m, pose, t):
    """Вольтар, грозовой змей: a winged serpent that swims in the air."""
    walk, hit, up, cast, fall = pose == "walk", t if pose == "hit" else 0, pose == "raise", pose == "cast", pose == "fall"
    phase = 2 * math.pi * t
    lift = 0 if fall else 24
    seg = 9
    widths = (11, 13, 13.4, 12.4, 11, 9.4, 7.6, 6)
    # the spine as a chain: each piece turns a little against the one before it
    amp = 3 if fall else 15
    def chain(i):
        if i == len(widths):
            m.box("fork0", (7, 7, 4), (9, 9, 16), "bolt", (24, "y", (8, 8, 4)), glow=14); m.box("fork1", (7, 7, 4), (9, 9, 16), "bolt", (-24, "y", (8, 8, 4)), glow=14); m.box("fork2", (7.2, 7.2, 4), (8.8, 8.8, 20), "bolt", glow=14)
            return
        w = widths[i]
        yaw = amp * math.sin(phase - i * .95) * (1 if i else .4)
        pitch = (-13 if i == 0 else 0) + 9 * math.sin(phase - i * .8 + 1) * (0 if fall else 1) + (0 if fall else (9, 7, 2, -4, -8, -8, -4, 4)[i])
        with m.bone((yaw, "y", (8, 8, 4)), (pitch, "x", (8, 8, 4))):
            h = w * .86
            mat = "vein" if i % 2 else "scale"
            m.box(f"seg{i}", (8 - w / 2, 8 - h / 2, 3), (8 + w / 2, 8 + h / 2, 3 + seg + 1.6), mat); m.box(f"under{i}", (8 - w * .36, 8 - h / 2 - 1, 3.4), (8 + w * .36, 8 - h / 2 + .6, 3 + seg + 1), "belly")
            m.box(f"fin{i}", (7.1, 8 + h / 2 - .6, 5), (8.9, 8 + h / 2 + w * .5, 8.6), "bolt", (32, "x", (8, 8 + h / 2, 5)), glow=12)
            if i in (1, 5):  # wings
                k = 1 if i == 1 else .56
                beat = 26 * math.sin(phase) if walk else 34 if up else -30 * hit if hit else 40 if cast else -34 if fall else 6
                for n, x, g in sides():
                    with m.bone((-(8 + beat) * g, "z", (x(8 - w / 2), 10, 6)), (16 * g, "y", (x(8 - w / 2), 10, 6))):
                        X = lambda v: x(8 - w / 2 - v * k)
                        m.box(f"arm{i}", (X(18), 9, 4), (X(-1), 12, 7.2), "scale"); m.box(f"web{i}", (X(18), 10.4, 6.6), (X(0), 10.4, 6.6 + 22 * k), "wing")
                        with m.bone(((-(14 + beat * .7)) * g, "z", (X(18), 10, 6)), (20 * g, "y", (X(18), 10, 6))):
                            m.box(f"arm2{i}", (X(36), 9.4, 4.4), (X(17.6), 11.6, 6.8), "scale"); m.box(f"web2{i}", (X(35), 10.5, 6.4), (X(18), 10.5, 6.4 + 19 * k), "wing"); m.box(f"hook{i}", (X(19.6), 9.4, -.6), (X(17.4), 11.6, 5), "horn", glow=9)
            with m.bone(shift=(0, 0, seg)):
                chain(i + 1)

    with m.bone((26 if up else 12 if cast else -20 * hit if hit else 0, "x", (8, lift + 8, 0)), shift=(0, lift + (0 if fall else 2 * math.sin(phase) if walk else 0), -26)):
        chain(0)
        with m.bone((8 * math.sin(phase + .9) * (0 if fall else 1), "y", (8, 8, 4)), ((16 if up or cast else -10 if fall else 0), "x", (8, 8, 4))):
            m.box("neck", (3, 3.4, -4), (13, 13, 5), "scale"); m.box("head", (1.6, 4, -14), (14.4, 14, -3), "vein"); m.box("snout", (3.2, 4.6, -23), (12.8, 10.6, -13), "scale"); m.box("ridge", (6, 10.2, -21), (10, 13, -11), "bolt", glow=11); m.box("mouth", (3.6, 3.4, -22.6), (12.4, 5, -10), "mouth", glow=6)
            gape = 26 if cast or up else 20 * hit + 6
            m.box("jaw", (3.4, .6, -21.6), (12.6, 3.8, -5), "belly", (-gape, "x", (8, 3.8, -5)))
            m.mirror("fang", (3.6, 1.6, -22), (5, 5.4, -20.4), "horn"); m.mirror("eye", (1.2, 9, -12), (2, 11.8, -8), "eye", glow=15); m.mirror("eyef", (2.4, 9.6, -14.4), (5.6, 11.6, -13.8), "eye", glow=15); m.mirror("nostril", (4.4, 9.6, -23.3), (6, 11, -21.4), "bolt", glow=9)
            m.mirror("horn1", (-.6, 12, -9), (3, 15.4, 3), "horn", (-22, "x", (2, 13, -8)), glow=6); m.mirror("horn2", (-1.4, 15.4, 1), (1.6, 18, 13), "horn", (-30, "x", (0, 14, 1)), glow=9); m.mirror("frill", (-4, 5, -5), (2, 13, -3.4), "bolt", (-30, "y", (2, 9, -4)), glow=10); m.mirror("whisker", (-5, 5.6, -20), (3.4, 6.8, -18.8), "bolt", (24, "y", (3.4, 6, -19)), glow=10)


MOBS = [shardling, cinderling, rimeguard, rotling, voltwisp]
BOSSES = [gromm, ignar, krista, rotroot, voltar]
BODY = {f.__name__: f for f in MOBS + BOSSES}
FIT = {"shardling": .8, "cinderling": .66, "rimeguard": .57, "rotling": .8, "voltwisp": .7, "gromm": .345, "ignar": .30, "krista": .36, "rotroot": .4, "voltar": .35}
SIZE = {f.__name__: 256 for f in MOBS} | {f.__name__: 512 for f in BOSSES}


def build(name):
    """The models of every pose, all on one texture."""
    frames = []
    for pose, t in BOSS_POSES if BODY[name] in BOSSES else MOB_POSES:
        m = Model(2 if BODY[name] in MOBS else 1.6, SIZE[name], FIT[name])
        BODY[name](m, pose, t)
        frames.append(m)
    frames[0].layout(frames[1:])
    frames[0].texture(lambda mat, f, w, h, who: SKINS[name][mat](f, w, h, who))
    for m in frames:
        m.image = frames[0].image
    return frames


if __name__ == "__main__":
    import sys
    from PIL import Image
    who = sys.argv[2:] or list(BODY)
    w, h = 300, 300
    sheet = None
    for j, n in enumerate(who):
        frames = build(n)
        big = BODY[n] in BOSSES
        views = [(0, 32, 12), (0, 205, 12), (3, 90, 6), (9, 40, 12), (11, 60, 10)] + ([(12, 40, 12), (13, 40, 12)] if big else [])
        if sheet is None:
            sheet = Image.new("RGBA", (w * 7, h * len(who)), (112, 128, 112, 255))
        for i, (f, yaw, pitch) in enumerate(views):
            sheet.alpha_composite(frames[f].render((w, h), 3.0 if big else 6.2, yaw, pitch, (8, 32 if big else 17, 8)), (i * w, j * h))
        used = max(y + hh for (_, y, _, hh, _) in frames[0].at.values())
        print(n, len(frames[0].boxes), "boxes, texture used", used, "of", frames[0].size, "json", len(str(frames[0].json("x"))) // 1024, "KB")
    sheet.save(sys.argv[1])
