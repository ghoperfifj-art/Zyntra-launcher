"""The pictures of the order window. They are letters of a font of our own, so the game draws them inside its usual window:
the card behind the text, the portrait, the bars, small signs in a line and the painted plates over the buttons."""
import math
import string

import numpy as np
from PIL import Image

import bodies
from bodies import noise, seeded, toned
from draw import Canvas, poly, ramp
from model import Model

ID = "zyntra_beasts"
FONT = f"{ID}:window"
KINDS = bodies.BEASTS + ["wolf", "cat", "parrot"]
CARD = (98, 80)  # one of the three parts of the card, in the window's own pixels
FACE = 72
BAR = (104, 10)
PLATE = (96, 18)
SIGN = 9

CARDS, FRAMES = "\ue000\ue001\ue002", "\ue003\ue004\ue005"
_faces = [chr(0xE010 + i) for i in range(18)]
_hp = [chr(0xE030 + i) for i in range(21)]
_xp = [chr(0xE050 + i) for i in range(21)]
PLATES = ["follow", "follow_on", "defend", "defend_on", "mine", "mine_on", "wait", "wait_on", "call", "next", "any", "rare", "grow", "grow_on", "str", "vit", "dig", "back", "close", "off"]
_plates = {n: chr(0xE080 + i) for i, n in enumerate(PLATES)}
SIGNS = ["heart", "star", "sword", "pick", "shield", "eye", "paw", "point"]
_signs = {n: chr(0xE0C0 + i) for i, n in enumerate(SIGNS)}
_minus = {2 ** i: chr(0xE100 + i) for i in range(9)}
_plus = {2 ** i: chr(0xE110 + i) for i in range(9)}


BLANK = f"{ID}:blank"  # letters as wide as the game's own that nobody sees
WIDE = {2: "i.:,!", 3: "l", 4: "tI ()", 5: "fkгк", 7: "ДЦЪдщъы", 8: "ЖФШЫЮю", 9: "Щ"}  # all other letters are 6 wide
LETTERS = string.ascii_letters + string.digits + " .:,!()-+/%" + "".join(chr(c) for c in range(0x410, 0x450)) + "Ёё"


def width(text):
    assert set(text) <= set(LETTERS), text
    return sum(next((n for n, letters in WIDE.items() if c in letters), 6) for c in text)


def gap(n):
    """Letters that only move the pen, n pixels to the right or back."""
    table, n, out = (_minus if n < 0 else _plus), abs(n), ""
    for k in sorted(table, reverse=True):
        while n >= k:
            out, n = out + table[k], n - k
    return out


def face(kind, stage):
    """The letter of a portrait: kind 0..7, stage 0..2 (only the five beasts grow armour)."""
    return _faces[kind * 3 + stage] if kind < 5 else _faces[15 + kind - 5]


def picture(text, w):
    """A picture w wide drawn around the pen without moving it: it starts at half its width to the left."""
    return gap(-(w // 2)) + text + gap(-(w + 1 - w // 2))


def card():
    return gap(-147) + CARDS[0] + gap(-1) + CARDS[1] + gap(-1) + CARDS[2] + gap(-148), gap(-147) + FRAMES[0] + gap(-1) + FRAMES[1] + gap(-1) + FRAMES[2] + gap(-148)


# ------------------------------------------------------------------ painting
def up(a, k):
    return a.repeat(k, 0).repeat(k, 1)


def scene(kind):
    """What stands behind the beast, 72 x 72."""
    w = h = FACE
    rng = seeded("scene", kind)
    y, x = np.mgrid[0:h, 0:w]
    g = y / h
    if kind == "stonemaw":  # a cave of crystals
        r = ramp("0b0f16 141b26 1f2a38 2d3d4e 3f5668")
        out = toned((0.25 + 0.5 * noise(w, h, rng, 9) * (1 - 0.6 * np.abs(g - .4))).clip(0, .99), r)
        for cx, top, ww, col in ((8, 30, 5, "2bd9cf"), (15, 44, 4, "12939a"), (62, 26, 6, "2bd9cf"), (55, 46, 4, "ee2f55"), (68, 50, 4, "ffa726"), (3, 52, 4, "ffa726")):
            m = poly(x + .5, y + .5, [(cx - ww, 72), (cx - ww * .7, top + 6), (cx, top), (cx + ww * .7, top + 6), (cx + ww, 72)])
            c = ramp(f"0a2a33 {col} e6fffa")
            out[m] = toned(np.where(x < cx, 0.9, 0.5) - 0.25 * (y - top) / 40, c)[m]
        for sx, l in ((20, 13), (30, 8), (43, 16), (52, 9)):
            m = np.abs(x - sx) < 4.5 * (1 - y / l); out[m & (y < l)] = toned(np.full((h, w), .15), r)[m & (y < l)]
    elif kind == "firemane":  # a mountain of fire
        r = ramp("7a2a3a b8443c e27a3e f6b45a fde08e fff4c4")
        out = toned((0.12 + 0.74 * g + 0.16 * (noise(w, h, rng, 12) - .5)).clip(0, .99), r)
        d = np.hypot(x - 20, y - 30); out[d < 12] = (255, 248, 214, 255); m = (d >= 12) & (d < 15); out[m, :3] = out[m, :3] * .5 + np.array((255, 240, 190)) * .5
        for hx, top, s, col in ((56, 24, 1.1, "8a3a34 a84c3a c8683e"), (6, 44, .7, "6e2c30 8a3a34 a84c3a")):
            m = y > top + s * np.abs(x - hx) + 1.6 * np.sin(x * .9); out[m] = toned(np.where(x < hx, .8, .35) + .1 * np.sin(y * .9), ramp(col))[m]
        m = (np.abs(x - 56 - (y - 24) * .16 * np.sin(y * .4)) < 1.4) & (y > 24) & (y < 58); out[m] = (255, 196, 84, 255)
        m = y > 60 + 1.6 * np.sin(x * .22); out[m] = toned(.35 + .5 * noise(w, h, rng, 5), ramp("9a4a2c c8743c e8a254 f8c87a"))[m]
    elif kind == "frostfang":  # lights over the snow
        r = ramp("071226 0d2140 173a66 2a5f94 5d9fc9")
        out = toned((0.05 + 0.5 * g).clip(0, .99), r)
        for k, col in enumerate(((70, 240, 190), (120, 160, 255))):
            a = 16 + 9 * k + 5 * np.sin(x * .12 + k * 2); f = np.exp(-((y - a) / 5.5) ** 2) * (0.55 + .45 * np.sin(x * .8 + k) ** 2)
            out[..., :3] = out[..., :3] * (1 - .6 * f[..., None]) + np.array(col) * .6 * f[..., None]
        for hx, top, s in ((14, 34, 1.0), (52, 28, .9), (34, 42, 1.2)):
            m = y > top + np.abs(x - hx) * s; out[m] = toned(np.where(x < hx, .95, .72) - .5 * (y > top + 9 + 2 * np.sin(x)), ramp("1d3c63 2d5a8c 6fa6cf cfe8f7 ffffff"))[m]
        m = y > 58 + 2 * np.sin(x * .15); out[m] = toned(.8 - .2 * noise(w, h, rng, 6), ramp("6d9cc4 b7d7ec e8f5fd ffffff"))[m]
        for _ in range(40):
            out[rng.integers(0, h), rng.integers(0, w)] = (255, 255, 255, 255)
    elif kind == "woodward":  # light between the trees
        r = ramp("0c2410 174019 27632a 4c9540 9fd26a e6f7a8")
        out = toned((0.62 - 0.35 * np.abs(x - 40) / 40 - .25 * np.abs(g - .3) + .12 * noise(w, h, rng, 6)).clip(.05, .95), r)
        for k in range(4):
            m = np.abs(x - 44 + 12 * k - (y * .5)) < 2.6; out[m, :3] = out[m, :3] * .72 + np.array((240, 255, 190)) * .28
        for tx, tw in ((6, 5), (20, 3), (58, 6), (70, 4)):
            m = np.abs(x - tx - np.sin(y * .1)) < tw; out[m] = toned(np.clip(.65 - np.abs(x - tx + 1) / tw * .5 + .1 * np.sin(x * 2.1 + np.sin(y * .5)), 0, .99), ramp("1b100a 33200f 523619 75522a"))[m]
        m = y > 60 + 2 * np.sin(x * .4) - 2 * np.abs(np.sin(x * 1.1)); out[m] = toned(.2 + .5 * noise(w, h, rng, 3), ramp("16330f 27591b 3f8429 63ad3a"))[m]
    elif kind == "stormwing":  # a thunderstorm
        r = ramp("37356e 5553a0 7d80cc a5abe6 c9d0f8 eef1ff")
        out = toned((.1 + .75 * noise(w, h, rng, 13) * (1 - .45 * g)).clip(0, .99), r)
        for x0, pts in ((14, (0, 6, -3, 8, 1, 9)), (60, (0, -7, 2, -9, -2, -8))):
            px = x0
            for k, dx in enumerate(pts):
                m = (np.abs(x - (px + (y - k * 10) / 10 * dx)) < 1.0) & (y >= k * 10) & (y < k * 10 + 10); out[m] = (255, 250, 200, 255); px += dx
                m2 = (np.abs(x - (px - dx + (y - k * 10) / 10 * dx)) < 2.4) & (y >= k * 10) & (y < k * 10 + 10) & ~m; out[m2, :3] = out[m2, :3] * .5 + np.array((255, 214, 80)) * .5
    else:
        sky = {"wolf": "2a2f52 58507c a86f86 f0a878 ffd9a0", "cat": "3a2417 6d4426 a9713a dfa75a ffdf9a", "parrot": "1f7fb0 3fa9cf 79d0e2 b8ecec e8fbf2"}[kind]
        out = toned((.05 + .85 * g).clip(0, .99), ramp(sky))
        col = {"wolf": "141a24 1f2b33 2f4240", "cat": "2b190f 48301c 6b4a2b", "parrot": "0f3d1c 1d6a2c 3a9a3c"}[kind]
        for k, (tx, top, s) in enumerate(((8, 26, .32), (24, 38, .4), (50, 32, .36), (66, 22, .3))):
            m = (np.abs(x - tx) < (y - top) * s * (.75 + .25 * ((y - top) % 9) / 9)) & (y > top); out[m] = toned(np.full((h, w), .25 + .15 * k), ramp(col))[m]
        m = y > 62; out[m] = toned(.3 + .3 * noise(w, h, rng, 4), ramp(col))[m]
    d = np.hypot((x - 36) / 36, (y - 36) / 36)
    out[..., :3] *= np.clip(1.12 - .4 * d ** 2, 0, 1)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


FRAME = {0: ramp("2a1a10 5b3a20 9a6a3a c99a5c f0cf96"), 1: ramp("23272f 444c59 8590a0 c0cad6 ffffff"), 2: ramp("4c2a06 a86a10 f0b52c ffe07a fffbdc")}


def head(kind):
    """Heads of the game's own pets, drawn with our fur."""
    m = Model(2, 128)
    if kind == "wolf":
        m.box("neck", (3.4, -3, 5), (12.6, 9, 13), "fur"); m.box("head", (3.6, 5, 1), (12.4, 12.6, 8), "fur"); m.box("snout", (5.8, 5, -4), (10.2, 8.8, 1), "light"); m.box("nose", (6.9, 7.8, -4.6), (9.1, 9, -3), "dark")
        m.mirror("ear", (3.4, 12, 4), (6.4, 16, 5.6), "fur"); m.mirror("inner", (4, 12.4, 3.8), (5.8, 14.8, 4), "pink"); m.mirror("eye", (4.4, 9, .6), (6, 10.4, 1), "eye", glow=15); m.mirror("cheek", (2.6, 3.4, 3), (4.4, 9.6, 8), "light"); m.box("collar", (3, .8, 4.6), (13, 3.2, 13.4), "red")
        skins = {"fur": bodies.fur(ramp("5b5654 8a8481 b5afaa d6d1cb efeae4")), "light": bodies.fur(ramp("8a8481 b5afaa d6d1cb efeae4 ffffff"))}
    elif kind == "cat":
        m.box("body", (4, -4, 5), (12, 6, 12), "fur"); m.box("head", (3.2, 5, 1), (12.8, 12.8, 8.6), "fur"); m.box("snout", (5.6, 5.2, -.8), (10.4, 8.2, 1), "light"); m.box("nose", (7, 7.4, -1.4), (9, 8.6, -.6), "pink")
        m.mirror("ear", (3.4, 12.6, 3.6), (6.4, 15.8, 5.4), "fur"); m.mirror("inner", (4, 12.8, 3.4), (5.8, 14.6, 3.6), "pink"); m.mirror("eye", (4.2, 8.8, .6), (6.4, 10.8, 1), "green", glow=15); m.mirror("whisker", (.8, 6.4, .2), (5.4, 6.8, .2), "light"); m.box("collar", (3.6, 3.4, 3.6), (12.4, 5.2, 12.4), "red")
        skins = {"fur": bodies.tiger(ramp("a85a1c c9742a e2913f f2b064 ffd394"), ramp("6e3410 7d3d14 8c4718")), "light": bodies.fur(ramp("d8c7b0 eadfce f8f2e8 ffffff"))}
    else:
        m.box("body", (4.4, -4, 4), (11.6, 6, 11), "fur"); m.box("head", (4.6, 5, 2), (11.4, 12.4, 9.4), "fur"); m.box("beak1", (6.6, 7, -2.6), (9.4, 10.4, 2), "dark"); m.box("beak2", (7, 4.8, -2.8), (9, 7.4, -.8), "dark"); m.mirror("face", (4.3, 6.4, 2.4), (4.6, 10.8, 6.4), "light"); m.mirror("eye", (4.1, 8.4, 3.4), (4.4, 10, 5), "eye", glow=15)
        for i, a in enumerate((-10, 14, 34)):
            m.box(f"crest{i}", (7.2, 12, 4 + i), (8.8, 16.6, 5.4 + i), "gold", (a, "x", (8, 12, 5)))
        m.mirror("wing", (3, -4, 4.6), (4.6, 4.6, 11), "blue"); m.mirror("eyefront", (4.8, 8.6, 1.7), (6, 10, 2), "eye", glow=15)
        skins = {"fur": bodies.fur(ramp("7d0f14 b81a1c e03028 f2563c ff8a63")), "light": bodies.plain(ramp("d8d0c4 f2ece2 ffffff"), .7)}
    skins |= {"dark": bodies.plain(ramp("0e0c0c 1d1a1a 33302f 565150")), "pink": bodies.plain(ramp("9a4a50 c9747a e8a0a2")), "eye": bodies.eye(ramp("241405 ffc93a ffe891 ffffff ffffff")), "green": bodies.eye(ramp("0b1d08 6fdc3a b6ff7a ffffff ffffff")),
              "red": bodies.plain(ramp("6b0d12 a8181c e0332c ff6a50")), "gold": bodies.plain(ramp("a86a10 f0b52c ffe07a fffbdc")), "blue": bodies.fur(ramp("0f2f86 1d50b8 2f7ae0 5da4f5 a5d2ff"))}
    m.layout()
    m.texture(lambda mat, f, w, h, who: skins[mat](f, w, h, who))
    return m


def portrait(kind, stage, built):
    """A beast before its land, in a frame of wood, steel or gold, 144 x 144."""
    im = Image.fromarray(up(scene(kind), 2), "RGBA")
    if kind in bodies.BODY:
        frames, worn = built[kind]
        m = frames[0] if stage == 0 else bodies.together(frames[0], worn[stage, 0])
        view = {"stonemaw": (4.3, 26, 10, (8, 10.8, 4)), "firemane": (4.8, 22, 6, (8, 15.2, 1)), "frostfang": (4.4, 25, 6, (9, 12.9, 0)), "woodward": (3.35, 34, 8, (8, 21.4, 4)), "stormwing": (3.7, 36, 9, (8, 15.6, 6))}[kind]
        beast = m.render(FACE * 2, view[0], view[1], view[2], view[3], sharp=2)
    else:
        beast = head(kind).render(FACE * 2, 6.6, 28, 8, (8, 6.6, 4), sharp=2)
    a = np.asarray(beast)
    solid = np.pad(a[..., 3] > 90, 2)
    rim = np.zeros_like(solid)
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        rim |= np.roll(solid, (i, j), (0, 1))
    rim = (rim & ~solid)[2:-2, 2:-2]
    dark = np.zeros((FACE * 2, FACE * 2, 4), np.uint8); dark[rim] = {"stonemaw": (186, 255, 246, 190), "firemane": (92, 24, 20, 235), "frostfang": (24, 44, 84, 215), "stormwing": (20, 22, 62, 230)}.get(kind, (8, 8, 14, 190))
    im.alpha_composite(Image.fromarray(dark, "RGBA")); im.alpha_composite(beast)
    n, r = FACE * 2, FRAME[stage]
    y, x = np.mgrid[0:n, 0:n]
    e = np.minimum(np.minimum(x, n - 1 - x), np.minimum(y, n - 1 - y))
    lit = np.where((x < n - 1 - y), 1, 0)
    out = np.asarray(im).copy()
    for k, (hi, lo) in enumerate(((1, 0), (1, 0), (4, 3), (4, 3), (3, 2), (3, 2), (2, 1), (2, 1), (0, 0), (0, 0))):
        m = e == k
        out[m, :3] = np.where(lit[m][:, None] == 1, r[hi], r[lo])
    corner = np.minimum(x, n - 1 - x) + np.minimum(y, n - 1 - y)
    out[corner < 22, :3] = r[2]; out[(corner < 22) & (corner > 17), :3] = r[1]; out[corner < 5, :3] = r[1]
    c = (np.abs(np.minimum(x, n - 1 - x) - 6) + np.abs(np.minimum(y, n - 1 - y) - 6)) < 4; out[c, :3] = r[4]
    out[..., 3] = 255
    return Image.fromarray(out, "RGBA")


def icon(built):
    """The mod's picture in the list of mods: the ore beast in its golden frame, 288 x 288."""
    return portrait("stonemaw", 2, built).resize((FACE * 4, FACE * 4), Image.Resampling.NEAREST)


def card_pictures():
    """The panel behind everything and its rim, which takes the beast's own colour."""
    w, h = CARD[0] * 3 * 2, CARD[1] * 2
    y, x = np.mgrid[0:h, 0:w]
    rng = seeded("card")
    e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    corner = np.minimum(x, w - 1 - x) + np.minimum(y, h - 1 - y)
    r = ramp("0d1017 141923 1b222f 242d3d 2f3a4d")
    t = 0.62 - 0.42 * y / h + 0.10 * (noise(w, h, rng, 26) - .5) + 0.05 * (((x + y) // 6) % 4 == 0)
    panel = toned(t.clip(.02, .97), r); panel[..., 3] = 236
    panel[(x > 156) & (y > 128) & (e > 8), :3] *= .82  # the strip under the signs
    panel[corner < 6] = 0
    rim = np.zeros((h, w, 4)); shade = np.where(x + y * 2 < (w + 2 * h) * .5, 255, 176)
    m = ((e < 4) | ((corner < 26) & (e >= 0))) & (corner >= 6)
    rim[m] = np.dstack([shade, shade, shade, np.full_like(shade, 255)])[m]
    m = (e == 1) | (e == 0); rim[m & (corner >= 6), :3] *= .45
    m = (e >= 8) & (e < 10) & (corner > 34); rim[m] = (255, 255, 255, 60)
    m = (corner > 14) & (corner < 20) & (e > 3); rim[m, :3] = 90
    return Image.fromarray(panel.astype(np.uint8), "RGBA"), Image.fromarray(rim.astype(np.uint8), "RGBA")


def bars():
    """Twenty one steps of the health bar, then of the experience bar."""
    w, h = BAR[0] * 2, BAR[1] * 2
    sheet = Image.new("RGBA", (w, h * 42))
    y, x = np.mgrid[0:h, 0:w]
    e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    corner = np.minimum(x, w - 1 - x) + np.minimum(y, h - 1 - y)
    for k in range(42):
        r = ramp("4a0a12 8e1626 d22b3c ff5a5f ffb0a8") if k < 21 else ramp("0c3a4a 0f6e86 18a8c0 4fe0e8 c4fbff")
        full = 4 + (w - 8) * (k % 21) / 20
        t = .72 - .5 * (y - 4) / (h - 8) + .1 * ((x + y) % 14 < 5)
        out = toned(t.clip(.05, .97), r)
        out[(x >= full), :3] = (24, 28, 38); out[(x >= full) & (y < 8), :3] = (14, 17, 24)
        if 0 < k % 21 < 20:
            out[(x >= full - 2) & (x < full), :3] = r[4]
        out[((x - 4) % 20 == 0) & (e >= 4) & (x > 6), :3] *= .72
        out[e < 4, :3] = (92, 102, 122); out[(e < 2), :3] = (12, 14, 20); out[(e >= 2) & (e < 4) & (y < h / 2), :3] = (150, 162, 184)
        out[corner < 4] = 0
        sheet.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA"), (0, k * h))
    return sheet


def sign(name, n=18):
    """Small signs, 18 x 18."""
    c = Canvas(n)
    X, Y = (c.x + .5) * 18 / n, (c.y + .5) * 18 / n
    red, gold, steel, wood = ramp("5a0a14 a81a28 ee3a44 ff8a84 ffd9d2"), ramp("6b3c04 c07a10 ffc42e ffe58a fffbdc"), ramp("2a303a 5a6574 98a4b4 d3dce6 ffffff"), ramp("2a170c 5b3820 8d5f34 bf8d55")
    if name == "heart":
        m = (np.hypot(X - 5.6, Y - 6.4) < 4) | (np.hypot(X - 12.4, Y - 6.4) < 4) | poly(X, Y, [(2.1, 8.2), (15.9, 8.2), (9, 16.4)])
        c.paint(m, .6 - .3 * (Y > 9) + .3 * (np.hypot(X - 5.4, Y - 5.6) < 1.6), red)
    elif name in ("star", "point"):
        a, r = np.arctan2(X - 9, 9.4 - Y), np.hypot(X - 9, Y - 9.4)
        k = np.abs((a / (2 * np.pi / 5) + .5) % 1 - .5) * 2
        c.paint(r < 3.6 + 4.6 * (1 - k) ** 1.1, .62 + .25 * (X + Y < 17) - .2 * (X + Y > 22), gold if name == "star" else ramp("0a4a2a 14894a 34d67a a0ffc4 eafff2"))
    elif name == "sword":
        U, V = X - (18 - Y), None
        c.paint((np.abs(X + Y - 18) < 1.9) & (X > 6.4) & (X < 16.4), .55 + .3 * (X + Y < 18), steel); c.paint((np.abs(X - Y + 5.4) < 1.3) & (np.abs(X + Y - 18) < 5.4), .6, gold); c.paint((np.abs(X + Y - 18) < 1.5) & (X < 5) & (X > 1.6), .5, wood)
    elif name == "pick":
        c.paint((np.abs(X + Y - 18.6) < 1.4) & (X < 13) & (X > 2), .55, wood); c.paint((np.abs(np.hypot(X - 3.4, Y - 14.6) - 12.4) < 1.6) & (X > 5) & (Y < 13), .5 + .3 * (np.hypot(X - 3.4, Y - 14.6) > 12.4), steel)
    elif name == "shield":
        m = (np.abs(X - 9) < 6.6) & (Y > 2) & (Y < 9) | poly(X, Y, [(2.4, 9), (15.6, 9), (9, 17)])
        c.paint(m, .5 + .25 * (X < 9), ramp("101f5c 2444a8 3f74e8 8db4ff dfeaff")); c.paint((np.abs(X - 9) < 1.1) & m & (Y > 3.4) & (Y < 14) | (np.abs(Y - 7.4) < 1.1) & m & (np.abs(X - 9) < 5), .8, gold, outline=False)
    elif name == "eye":
        c.paint(((X - 9) / 8) ** 2 + ((Y - 9) / 4.8) ** 2 < 1, .92, steel); c.paint(np.hypot(X - 9, Y - 9) < 3.6, .5, ramp("0a4f58 12939a 2bd9cf 7dfbe6")); c.paint(np.hypot(X - 9, Y - 9) < 1.6, 0, steel, outline=False)
    else:  # paw
        c.paint(((X - 9) / 5.2) ** 2 + ((Y - 12) / 4.2) ** 2 < 1, .6, ramp("4a2f1a 8a5c33 c99058 f2c890"))
        for x, y in ((3.6, 8), (7, 4.6), (11, 4.6), (14.4, 8)):
            c.paint(((X - x) / 1.9) ** 2 + ((Y - y) / 2.5) ** 2 < 1, .6, ramp("4a2f1a 8a5c33 c99058 f2c890"))
    return c.outline()


PLATE_LOOK = {  # colours, sign
    "follow": ("0f3d24 17603a 238a52 4cc07e", "paw"), "defend": ("4a1216 77202a b13540 ea6a6a", "shield"), "mine": ("4a3208 7a5410 b5821c f0bd48", "pick"), "wait": ("272b52 3d437d 5a63b0 929cf0", "eye"),
    "call": ("123c50 1b6078 2b8cac 62c8e2", "horn"), "next": ("38234f 5a3a7e 8157b3 b98cf0", "turn"), "any": ("30343c 4b515d 6d7584 a5afc0", "ore"), "rare": ("0c4650 12727c 1fa6ac 66ece2", "gem"), "grow": ("3a2f14 5e4d20 8a7334 c9b06a", "up"),
    "grow_on": ("6a3a02 9a5c06 bf7d10 ffdf7a", "up"), "str": ("4a1216 77202a b13540 ea6a6a", "sword"), "vit": ("5a0f2a 8f1c44 cf3566 ff83a4", "heart"), "dig": ("4a3208 7a5410 b5821c f0bd48", "pick"), "back": ("2a2d34 40454f 5c6370 929bab", "left"), "close": ("2a2d34 40454f 5c6370 929bab", "cross"),
    "off": ("1c1e23 282b31 363a42 4d525d", "point"),
}


def big_sign(name):
    """Signs only the plates use, 28 x 28."""
    c = Canvas(28)
    X, Y = (c.x + .5) * 18 / 28, (c.y + .5) * 18 / 28
    gold, steel, white = ramp("6b3c04 c07a10 ffc42e ffe58a fffbdc"), ramp("2a303a 5a6574 98a4b4 d3dce6 ffffff"), ramp("30343c 8d96a6 dfe5ee ffffff")
    if name == "horn":
        r = np.hypot(X - 10, Y - 3.4); m = (np.abs(r - 8) < 1.0 + .22 * (X - 1)) & (Y > 4) & (X > 1.6); c.paint(m, .5 + .3 * (r < 8), ramp("5b3820 a87a48 e0bd84 fff0cf")); c.paint((X > 14.6) & (X < 17) & (Y > 2.6) & (Y < 9.6), .7, gold)
        for k in (0, 1):
            c.paint((np.abs(np.hypot(X - 14, Y - 4) - 3.2 - 2.2 * k) < .5) & (Y < 3.2) & (X > 9), .95, white, outline=False)
    elif name == "turn":
        r = np.hypot(X - 9, Y - 9); c.paint((np.abs(r - 5.4) < 1.3) & ~((X > 9) & (Y < 9) & (Y > 4.6)), .8, white); c.paint(poly(X, Y, [(9.6, .4), (9.6, 7.4), (15, 3.8)]), .95, white)
    elif name in ("ore", "gem"):
        c.paint((np.abs(X - 9) < 7) & (np.abs(Y - 9) < 7), .45 + .15 * (X + Y < 18), ramp("26282e 4b4f58 6c717c 8d93a0"))
        for x, y, q in ((6, 6, 2.2), (12, 8, 2.4), (7, 12, 2.4), (12.4, 13, 1.6)):
            c.paint(np.abs(X - x) + np.abs(Y - y) < q, .7 + .25 * (X + Y < x + y), ramp("0a4f58 12939a 2bd9cf 7dfbe6 e6fffa") if name == "gem" else steel)
    elif name == "up":
        c.paint(poly(X, Y, [(9, 1.4), (16, 8.6), (11.6, 8.6), (11.6, 16.4), (6.4, 16.4), (6.4, 8.6), (2, 8.6)]), .62 + .3 * (X < 9), ramp("0a4a2a 14894a 34d67a a0ffc4 eafff2"))
    elif name == "left":
        c.paint(poly(X, Y, [(1.6, 9), (8.6, 2), (8.6, 6.4), (16.4, 6.4), (16.4, 11.6), (8.6, 11.6), (8.6, 16)]), .8, white)
    elif name == "cross":
        c.paint(((np.abs(X - Y) < 1.8) | (np.abs(X + Y - 18) < 1.8)) & (np.abs(X - 9) < 6.4) & (np.abs(Y - 9) < 6.4), .75, ramp("4a1216 b13540 ff6a6a ffc4bc"))
    else:
        return sign(name, 28)
    return c.outline()


def plate(name):
    """What lies over a button: a coloured plate with its sign. The rim of the game's button stays seen around it."""
    w, h = PLATE[0] * 2, PLATE[1] * 2
    on = name.endswith("_on")
    look = PLATE_LOOK.get(name) or PLATE_LOOK[name[:-3]]
    r = ramp(look[0])
    y, x = np.mgrid[0:h, 0:w]
    e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    corner = np.minimum(x, w - 1 - x) + np.minimum(y, h - 1 - y)
    t = (.62 if not on else .82) - .34 * y / h + .06 * (((x - y) // 8) % 3 == 0)
    out = toned(t.clip(.02, .97), r)
    out[(e >= 2) & (e < 4) & (x + 3 * y < w * .5 + 40), :3] = r[3]; out[(e >= 2) & (e < 4) & (x + 3 * y >= w * .5 + 40), :3] = r[0]; out[e < 2, :3] = np.array(r[0]) * .5
    if on:
        out[(e >= 2) & (e < 4), :3] = (255, 236, 150)
    well = (x > 5) & (x < 35) & (y > 3) & (y < h - 4)
    out[well, :3] = out[well, :3] * .55
    out[corner < 3] = 0
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    im.alpha_composite(big_sign(look[1]).image(), (6, 4))
    if on and name != "grow_on":  # a tick: this is what it does now
        c = Canvas(18); X, Y = c.x + .5, c.y + .5
        c.paint(((np.abs((Y - 13.4) - (X - 7)) < 2) & (X > 2.4) & (X < 7.6)) | ((np.abs((Y - 13.4) + 1.3 * (X - 7)) < 2.4) & (X >= 6.6) & (X < 15.6)), .85, ramp("0a4a2a 14894a 5cf09a d8ffe6"))
        im.alpha_composite(c.outline().image(), (w - 24, 8))
    return im


def build(w, png, built):
    """The font and its pictures; built: name -> (frames, worn) from bodies.build."""
    panel, rim = card_pictures()
    sheet = Image.new("RGBA", (panel.width, panel.height * 2)); sheet.paste(panel, (0, 0)); sheet.paste(rim, (0, panel.height)); png("font/card", sheet)
    faces = Image.new("RGBA", (FACE * 2 * 6, FACE * 2 * 3))
    for i in range(18):
        kind, stage = (KINDS[i // 3], i % 3) if i < 15 else (KINDS[i - 10], 0)
        faces.paste(portrait(kind, stage, built), (i % 6 * FACE * 2, i // 6 * FACE * 2))
    png("font/faces", faces.quantize(255, Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE))
    png("font/bars", bars())
    plates = Image.new("RGBA", (PLATE[0] * 4, PLATE[1] * 2 * 10))
    for i, n in enumerate(PLATES):
        plates.paste(plate(n), (i % 2 * PLATE[0] * 2, i // 2 * PLATE[1] * 2))
    png("font/plates", plates)
    signs = Image.new("RGBA", (SIGN * 2 * len(SIGNS), SIGN * 2))
    for i, n in enumerate(SIGNS):
        signs.paste(sign(n).image(), (i * SIGN * 2, 0))
    png("font/signs", signs)
    bitmap = lambda file, height, ascent, chars: {"type": "bitmap", "file": f"{ID}:font/{file}.png", "height": height, "ascent": ascent, "chars": chars}
    rows = lambda s, n: ["".join(s[i:i + n]) for i in range(0, len(s), n)]
    w(f"assets/{ID}/font/blank.json", {"providers": [{"type": "space", "advances": {c: width(c) for c in LETTERS}}]})
    w(f"assets/{ID}/font/window.json", {"providers": [
        {"type": "space", "advances": {" ": 4, **{c: -n for n, c in _minus.items()}, **{c: n for n, c in _plus.items()}}},
        bitmap("card", CARD[1], 11, [CARDS, FRAMES]), bitmap("faces", FACE, 7, rows(_faces, 6)), bitmap("bars", BAR[1], -1, _hp + _xp), bitmap("plates", PLATE[1], 12, rows(list(_plates.values()), 2)), bitmap("signs", SIGN, 8, ["".join(_signs.values())])]})


if __name__ == "__main__":
    import sys
    got = {}
    built = {n: bodies.build(n) for n in bodies.BEASTS}
    build(lambda p, v: None, lambda n, im: got.__setitem__(n, im.convert("RGBA")), built)
    faces, plates = got["font/faces"], got["font/plates"]
    sheet = Image.new("RGBA", (faces.width + plates.width + 20, max(faces.height + 340, plates.height + 60)), (60, 64, 70, 255))
    sheet.alpha_composite(faces, (0, 0)); sheet.alpha_composite(plates, (faces.width + 20, 0)); sheet.alpha_composite(got["font/card"], (0, faces.height + 8)); sheet.alpha_composite(got["font/bars"].crop((0, 20 * 9, 208, 20 * 13)), (600, faces.height + 8)); sheet.alpha_composite(got["font/bars"].crop((0, 20 * 33, 208, 20 * 37)), (600, faces.height + 100)); sheet.alpha_composite(got["font/signs"].resize((288, 36), 0), (600, faces.height + 200))
    sheet.save(sys.argv[1])
