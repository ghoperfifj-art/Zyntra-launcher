"""Swords, pickaxes, axes, shovels and hoes: every ore has shapes of its own."""
import numpy as np

from draw import Canvas, bevel, poly, ramp, smooth

# main: the ore; trim: fittings; grip: the handle; glow: a bright accent. Darkest first.
LOOK = {
    "amber": dict(main="4a1c04 8f420a cf7012 f59f28 ffc956 ffe9a0 fffbe0", trim="142e12 27501f 3f7a2c 66a83e 9ed45c", grip="241307 44260f 6b4019 94602b bd8748", glow="fff3b8"),
    "silver": dict(main="272d3f 5c6880 8795ab b0bdcd d6e0ea f2f7fc ffffff", trim="101a4d 1f3490 3a5fd6 74a0ff c4dcff", grip="161a2e 2a3152 434e7d 6877ab 96a5d2", glow="8fd0ff"),
    "cobalt": dict(main="071238 11297a 1c46ba 2f6fee 5ea0ff a3d0ff ecf7ff", trim="1a1c22 3a3f4a 666e7d 98a2b3 d0d8e4", grip="0f1013 24262c 3d414a 5b616d 858d9b", glow="ffd23e"),
    "ruby": dict(main="37020c 7a0a20 b71430 e63049 ff6266 ffa58c ffe9c9", trim="4a2604 8f550c d08a1a f7bd3c ffe98e", grip="24060a 4a0f15 731d1f 9c3530 c45d49", glow="ffb347"),
    "sapphire": dict(main="032043 083f7a 0b69b0 1c9bdb 55cdf3 a5f0fb f1ffff", trim="4d5a66 8fa0aa c4d3d6 ecf5f2 ffffff", grip="0a2230 14404f 1f6470 39908f 72bfae", glow="7dfce8"),
    "titanium": dict(main="14161b 383d46 5e6570 8b939f b9c0ca e1e6ec ffffff", trim="4a1503 9c3208 e85d10 ff9434 ffd68a", grip="08090b 191b20 2b2e36 41464f 636a76", glow="ff7a1c"),
    "mythril": dict(main="04302a 0c5a4c 178f76 33c79f 78ecc4 c0ffe4 f6fffb", trim="3b4356 77839a adb9cb dbe5ee ffffff", grip="17261c 2c4a34 497050 73997a a8c9a8", glow="b9fff0"),
    "adamant": dict(main="12040b 34101f 5c1a35 8a2a4f b84870 e07c98 ffc4cd", trim="3a2f28 75654f ae9d7d dccfae fbf4dc", grip="0b080a 1f171b 35282e 514048 75616a", glow="ff3b30"),
    "astral": dict(main="150a3d 38209b 6240dd 8f74ff bca9ff e3dcff ffffff", trim="06323f 0c6b80 16adc0 5ce8ea c9ffff", grip="0d0a22 201a4a 383079 5a50a8 8a80d6", glow="7df9ff"),
}
for _k, _v in LOOK.items():
    LOOK[_k] = {a: ramp(b) for a, b in _v.items()}


def new(name):
    c = Canvas(32)
    c.look = LOOK[name]
    return c


def grip(c, u0, u1, style="wood", r=0.8, ramp_=None):
    """The handle along the diagonal."""
    g = c.look["grip"] if ramp_ is None else ramp_
    m = (c.u >= u0) & (c.u <= u1) & (np.abs(c.v) <= r)
    t = 0.55 + 0.35 * (c.v > 0.2) - 0.3 * (c.v < -0.2)
    if style == "wrap":
        t = t - 0.35 * (np.floor((c.u + c.v) / 1.42) % 3 == 0)
    elif style == "ring":
        t = t - 0.4 * (np.floor(c.u / 2.83) % 2 == 0)
    elif style == "knot":
        t = t - 0.25 * (np.sin(c.u * 1.7) > 0.5)
    c.paint(m, t, g)


def disc(c, u, v, r, ramp_, base=0.55):
    d = np.hypot(c.u - u, c.v - v)
    c.paint(d <= r, base + 0.4 * ((c.v - v) + 0.0 > 0.35 * r) - 0.3 * ((c.v - v) < -0.35 * r), ramp_)


def blade(c, u0, u1, up, low, mid=lambda u: 0 * u, ridge=True, ramp_=None, light=0.0):
    """A blade between two edge curves (functions of u) around a middle line."""
    u, v = c.u, c.v - mid(c.u)
    hu, hl = up(u), low(u)
    m = (u >= u0) & (u <= u1) & (v <= hu) & (v >= -hl)
    p = np.where(v >= 0, v / np.maximum(hu, .1), v / np.maximum(hl, .1))
    t = np.where(v > 0.3, 0.62, np.where(v < -0.3, 0.34, 0.5)) + 0.25 * (p > 0.62) - 0.16 * (p < -0.62)
    if ridge:
        t = np.where(np.abs(v) < 0.4, 0.86, t)
    t = t + light * (u - u0) / (u1 - u0)
    c.paint(m, t.clip(0, 0.999), c.look["main"] if ramp_ is None else ramp_)
    return m


def spark(c, points, colour=None):
    for u, v in points:
        d = np.hypot(c.u - u, c.v - v)
        y, x = np.unravel_index(np.argmin(d), d.shape)
        c.dot(x, y, c.look["glow"][0] if colour is None else colour)


def sword(name):
    c = new(name)
    L, U, V = c.look, c.u, c.v
    if name == "amber":  # a wooden club set with teeth of amber
        teeth = np.abs(((U - 12.5) % 4.6) - 2.3) / 2.3
        m = (U > 12.4) & (U < 33.5) & (np.abs(V) < 5.3 - 3.0 * teeth) & (np.abs(V) > 1.4)
        c.paint(m, 0.45 + 0.35 * (V > 0) + 0.2 * (teeth < 0.35), L["main"])
        c.paint((U > 9.5) & (U < 34.4) & (np.abs(V) < 2.3 - 1.4 * smooth(U, 31, 35)), 0.55 + 0.25 * (V > 0.8) - 0.3 * (V < -0.8) - 0.18 * (np.sin(U * 1.9 + V) > 0.75), L["grip"])
        c.paint((np.abs(V) < 0.4) & (U > 14) & (U < 31) & (np.floor(U / 2.9) % 2 == 0), 0.8, L["main"], outline=False)
        grip(c, -0.5, 9.6, "wood")
        for k in (2.2, 5.2, 8.2):
            c.paint((np.abs(U - V * 0.5 - k) < 0.8) & (np.abs(V) < 1.5), 0.6 + 0.3 * (V > 0), L["trim"])
        c.paint(((U - 10.5) / 3.4) ** 2 + ((V - 3.2) / 1.3) ** 2 < 1, 0.5 + 0.35 * (V > 3.2), L["trim"])
    elif name == "silver":  # a long knight's sword with blue enamel
        blade(c, 10, 38.4, lambda u: 1.75 * (1 - smooth(u, 33.5, 39)), lambda u: 1.75 * (1 - smooth(u, 33.5, 39)), light=0.12)
        c.paint((np.abs(V) < 0.4) & (U > 12) & (U < 29) & (np.floor(U / 2.12) % 2 == 0), 0.55, L["trim"], outline=False)
        c.paint((np.abs(U - 9.6 - 0.02 * V * V) < 1.1) & (np.abs(V) < 7.4), 0.5 + 0.35 * (V > 0) + 0.15 * (np.abs(V) > 6), L["main"])
        grip(c, 1.8, 8.4, "wrap", ramp_=L["trim"])
        disc(c, 0.6, 0, 1.7, L["main"], 0.6)
        disc(c, 9.7, 0, 1.25, L["trim"], 0.62)
    elif name == "cobalt":  # a heavy riveted falchion
        belly = lambda u: 1.7 + 3.7 * smooth(u, 12, 31) - 5.2 * smooth(u, 32, 37)
        blade(c, 11, 36.4, lambda u: 2.5 - 3.4 * smooth(u, 29.5, 36.5), belly, ridge=False)
        c.paint((U > 11) & (U < 30) & (V > 1.3) & (V < 2.6), 0.4 + 0.3 * (V > 1.9), L["trim"])
        spark(c, [(u, 1.95) for u in (13.5, 18.2, 22.9, 27.6)], L["glow"][0])
        c.paint((U > 15) & (U < 29) & (np.abs(V + 0.75) < 0.4), 0.05, L["main"], outline=False)
        c.paint((np.abs(U - 10) < 1.5) & (np.abs(V) < 4.6), 0.45 + 0.35 * (V > 1) - 0.2 * (V < -2), L["trim"])
        spark(c, [(10, 3.4), (10, -3.4)], L["glow"][0])
        grip(c, 0.6, 8.6, "ring", 1.2)
        c.paint((U < 0.9) & (U > -1.6) & (np.abs(V) < 2), 0.55 + 0.3 * (V > 0), L["trim"])
    elif name == "ruby":  # a flamberge: a blade like a tongue of fire
        wave = lambda u: 0.95 * np.sin((u - 10) * 0.78)
        blade(c, 11, 38, lambda u: 2.5 * (1 - 0.95 * smooth(u, 24, 38.5)) + 0.2, lambda u: 2.5 * (1 - 0.95 * smooth(u, 24, 38.5)) + 0.2, wave, light=0.25)
        hot = (U > 12) & (U < 30) & (np.abs(V - wave(U)) < 0.4)
        c.paint(hot, 0.75, L["trim"], outline=False)
        c.paint((np.abs(U - 10 - 0.055 * V * V) < 1.15) & (np.abs(V) < 6.6), 0.5 + 0.4 * (V > 0), L["trim"])
        c.paint((np.hypot(U - 13.2, np.abs(V) - 6.2) < 1.2), 0.75, L["trim"])
        grip(c, 1.5, 8.6, "wrap")
        disc(c, 9.8, 0, 1.6, L["main"], 0.6)
        disc(c, 0.4, 0, 1.6, L["trim"], 0.6)
        spark(c, [(33, 3.6), (28.5, -4.6), (36.6, -2.6)])
    elif name == "sapphire":  # a curved blade like a breaking wave
        mid = lambda u: 4.4 * np.sin(np.clip((u - 9) / 31, 0, 1) * np.pi) - 1.4
        blade(c, 10, 38.5, lambda u: 2.0 * (1 - smooth(u, 31, 39)) + 0.25, lambda u: 2.4 * (1 - smooth(u, 27, 39)) + 0.2, mid, ridge=False, light=0.12)
        crest = V - mid(U) - 2.0 * (1 - smooth(U, 31, 39))
        c.paint((U > 13) & (U < 36) & (np.abs(crest) < 0.75), 0.9 - 0.25 * (np.sin(U * 2.2) > 0.2), L["trim"], outline=False)
        c.paint((U > 14) & (U < 36) & (np.abs(V - mid(U) + 0.8) < 0.4) & (np.floor(U / 1.42) % 3 < 2), 0.85, L["main"], outline=False)
        for s in (1, -1):
            c.paint((np.abs(np.hypot(U - 10.6, V - s * 3.1) - 2.4) < 0.85) & (U < 11.8), 0.6 + 0.3 * (V > 0), L["trim"])
        grip(c, 1.5, 9, "ring")
        disc(c, 10, 0, 1.5, L["trim"], 0.65)
        disc(c, 0.4, 0, 1.6, L["trim"], 0.62)
        spark(c, [(20, 7.4), (25.5, 7.2), (30, 5.6)])
    elif name == "titanium":  # a straight blade with a slanted tip and a hot line of energy
        m = (U > 11) & (U < 37.6 - 1.25 * np.abs(V - 2.1)) & (V < 2.3) & (V > -2.4)
        c.paint(m, 0.5 + 0.4 * (V > 1.5) - 0.12 * (V < -0.7) + 0.35 * (V < -1.8), L["main"])
        c.paint((U > 12) & (U < 33) & (np.abs(V + 0.35) < 0.4), 0.55 + 0.35 * (np.floor(U / 2.83) % 2), L["trim"], outline=False)
        for k in (17.3, 24.4):
            c.paint((np.abs(U - V * 0.8 - k) < 0.5) & (V < 2.3) & (V > 0.3), 0.0, L["grip"], outline=False)
        c.paint(poly(U, V, [(7.6, -3.2), (11.4, -4.6), (12, 0), (12.6, 4.4), (9, 4.4), (8, 0)]), 0.45 + 0.4 * (V > 2), L["grip"])
        spark(c, [(10, 3), (10, 0), (10, -3)])
        grip(c, -0.6, 8, "ring", 1.2)
    elif name == "mythril":  # an elven leaf blade
        leaf = lambda u: 0.9 + 2.9 * np.sin(np.clip((u - 10) / 28.5, 0, 1) ** 0.85 * np.pi) - 0.9 * smooth(u, 34, 38.5)
        blade(c, 10.5, 38.2, leaf, leaf, light=0.1)
        vein = np.abs(((U - np.abs(V) * 1.1) % 4.4) - 2.2) < 0.45
        c.paint(vein & (U > 15) & (U < 33) & (np.abs(V) < leaf(U) - 0.9) & (np.abs(V) > 0.5), 0.2, L["main"], outline=False)
        for s in (1, -1):
            w = np.abs(V * s - 0.6 - 3.3 * np.sin(np.clip((U - 8.4) / 9, 0, 1) * np.pi / 2)) < 0.85
            c.paint(w & (U > 8.6) & (U < 16.5), 0.55 + 0.3 * (V > 0), L["trim"])
        grip(c, 1.2, 9, "wrap")
        disc(c, 9.4, 0, 1.35, L["main"], 0.72)
        c.paint(((U + 0.2) / 2.2) ** 2 + (V / 1.3) ** 2 < 1, 0.6 + 0.3 * (V > 0), L["trim"])
    elif name == "adamant":  # a jagged cleaver with burning cracks
        saw = ((U - 12) % 5.2) / 5.2
        up, low = 2.6 + 2.6 * saw, 3.1 - 1.9 * smooth(U, 31, 37)
        m = (U > 11) & (U < 37.4 - 0.7 * np.abs(V - 1.6)) & (V < up) & (V > -low)
        c.paint(m, 0.4 + 0.35 * (V > up - 1.3) - 0.15 * (V < -0.7) + 0.4 * (V < -low + 0.85), L["main"])
        crack = np.abs(V - 0.9 * np.sin(U * 0.9) - 0.5 * np.sin(U * 2.3)) < 0.42
        c.paint(crack & (U > 12.5) & (U < 33), 0.99, ramp("000000 ff3b30 ff6a3a ffb36b"), outline=False)
        for s in (1, -1):
            c.paint((np.abs(V * s - 1.6 - 0.62 * (12.5 - U)) < 1.15 + 0.14 * (U - 8)) & (U > 5.4) & (U < 12) & (V * s > 0.8), 0.6 + 0.3 * (V > 0), L["trim"])
        grip(c, 1.2, 10.4, "knot", 1.2)
        c.paint(np.hypot(U - 10.6, V) < 2, 0.6 + 0.25 * (V > 0), L["trim"])
        spark(c, [(10.8, 0.8), (10.8, -0.8)])
        disc(c, 0, 0, 1.7, L["trim"], 0.6)
    else:  # astral: four crystals held in line by starlight
        for u, h, w in ((15.2, 4.3, 3.6), (23, 3.5, 3.2), (29.6, 2.9, 2.6), (35.4, 2.4, 2.0)):
            d = np.abs(U - u) / h + np.abs(V) / w
            t = 0.45 + 0.32 * (V > 0.3) + 0.25 * (np.abs(V) < 0.4) + 0.012 * (u - 15)
            c.paint(d < 1, t.clip(0, .99), L["main"] if u < 28 else L["trim"])
        c.paint((np.abs(np.hypot((U - 10.2) * 1.5, V) - 5) < 0.95), 0.6 + 0.3 * (V > 0), L["trim"])
        grip(c, 1.6, 9.6, "ring")
        for r1, r2 in ((3.0, 0.9), (0.9, 3.0)):
            c.paint(((np.abs(U - 0.6) / r1) + (np.abs(V) / r2)) < 1, 0.85, L["main"])
        spark(c, [(19.4, 0), (26.5, 0), (32.6, 0), (19, 4.6), (28, -4.4), (33.6, 4.2), (13, -6.4)])
    return c.outline().image()


def arc(c, u0, k, span, thick, tone=0.0, ramp_=None, taper=1.0, wave=0.0, lean=0.0):
    """A pick's head: an arc across the handle, bent back towards the hand."""
    mid = u0 - k * c.v ** 2 + wave * np.sin(c.v * 1.15) + lean * c.v
    th = thick * (1 - (np.abs(c.v) / span) ** 2 * taper)
    m = (np.abs(c.v) < span) & (np.abs(c.u - mid) < th)
    c.paint(m, (0.5 + 0.3 * (c.u - mid > th * 0.25) - 0.2 * (c.u - mid < -th * 0.35) + 0.12 * (c.v > 2) + tone).clip(0, .99), c.look["main"] if ramp_ is None else ramp_)
    return mid


def pickaxe(name):
    c = new(name)
    L, U, V = c.look, c.u, c.v
    end = 29.5
    if name == "amber":
        grip(c, -0.5, end + 1, "knot")
        arc(c, 28.6, 0.03, 12.5, 1.5, ramp_=L["grip"], taper=0.2)
        for s in (1, -1):
            c.paint((np.abs(U - (28.6 - 0.035 * V * V)) < 2.6 * (1 - (np.abs(V) - 7) / 8.6)) & (V * s > 7) & (V * s < 15.4), 0.5 + 0.35 * (U > 25 - 0.0 * V), L["main"])
        for k in (-1.4, 1.4):
            c.paint((np.abs(U - 28.4 - V * k / 1.4 * 0.9) < 0.8) & (np.abs(V) < 2.6), 0.65, L["trim"])
        c.paint(((U - 24.6) / 1.4) ** 2 + ((V + 3) / 2.4) ** 2 < 1, 0.6, L["trim"])
    elif name == "silver":
        grip(c, 0, end, "ring", ramp_=L["trim"])
        arc(c, 28.6, 0.036, 15.4, 1.75, 0.08)
        for s in (1, -1):
            c.paint((np.abs(V * s - 11.5) < 0.6) & (np.abs(U - (28.6 - 0.036 * V * V)) < 1.6), 0.5, L["trim"], outline=False)
        disc(c, 28.4, 0, 2.3, L["main"], 0.62)
        disc(c, 28.4, 0, 1.2, L["trim"], 0.65)
        disc(c, 0.2, 0, 1.4, L["main"], 0.6)
    elif name == "cobalt":
        grip(c, -0.4, end, "ring", 1.2)
        arc(c, 27.6, 0.02, 14.4, 2.5, taper=0.55)
        c.paint((np.abs(U - 27.6) < 3.1) & (np.abs(V) < 3), 0.45 + 0.3 * (V > 1) + 0.15 * (U > 29), L["trim"])
        spark(c, [(27.6, 1.8), (27.6, -1.8), (25.4, 8.6), (25.4, -8.6)])
        for s in (6.2, -6.2):
            c.paint((np.abs(V - s) < 0.5) & (np.abs(U - (27.6 - 0.02 * V * V)) < 2.2), 0.05, L["main"], outline=False)
    elif name == "ruby":
        grip(c, 0, end, "wrap")
        mid = arc(c, 28.4, 0.036, 15.2, 2.1, 0.02, wave=0.85)
        c.paint((np.abs(U - mid) < 0.45) & (np.abs(V) < 11), 0.75, L["trim"], outline=False)
        c.paint(poly(U, V, [(25.6, 0), (28.6, 2.6), (33, 0.6), (30.2, -0.4), (28.6, -2.6)]), 0.6 + 0.3 * (V > 0), L["trim"])
        disc(c, 28.4, 0, 1.3, L["main"], 0.65)
        disc(c, 0.2, 0, 1.4, L["trim"], 0.6)
        spark(c, [(31, 8), (31.4, -8), (18.6, 11.6)])
    elif name == "sapphire":  # an anchor
        grip(c, 0, 30, "ring")
        arc(c, 29.6, 0.052, 13.6, 1.6, 0.05, taper=0.35)
        for s in (1, -1):
            c.paint(poly(U, V * s, [(17.2, 14.2), (22.6, 14.6), (24.4, 9.6), (20.8, 11.2)]), 0.62 + 0.3 * (V > 0), L["main"])
        c.paint((np.abs(np.hypot(U - 32.4, V) - 2.1) < 0.9), 0.65 + 0.25 * (V > 0), L["trim"])
        c.paint((np.abs(U - 25.8) < 0.8) & (np.abs(V) < 4), 0.65, L["trim"])
        c.paint((np.abs(U - 8 - V * 0.9) < 0.7) & (np.abs(V) < 1.8), 0.8, L["trim"])
        c.paint((np.abs(U - 15 - V * 0.9) < 0.7) & (np.abs(V) < 1.8), 0.8, L["trim"])
    elif name == "titanium":
        grip(c, -0.6, end, "ring", 1.2)
        for s in (1, -1):
            m = poly(U, V * s, [(25.6, 0), (30.6, 0), (31, 4.4), (19.4, 15.4), (22.2, 9.6), (26.2, 4)])
            c.paint(m, bevel(m, 0.5 + 0.14 * s, 0.32, 0.25), L["main"])
            line = np.abs((U - 29.2) + 0.78 * (V * s - 3)) < 0.55
            c.paint(line & (V * s > 3.4) & (V * s < 11), 0.75, L["trim"], outline=False)
        c.paint((np.abs(U - 28) < 2.4) & (np.abs(V) < 1.8), 0.4 + 0.3 * (V > 0.5), L["grip"])
        spark(c, [(28.4, 0)])
    elif name == "mythril":
        grip(c, 0, end, "wrap")
        arc(c, 29.6, 0.05, 14.2, 1.45, 0.12, taper=0.9)
        for s in (1, -1):
            c.paint((np.abs(np.hypot(U - 19.6, V * s - 11.6) - 1.8) < 0.7) & (U < 20.6), 0.7, L["main"])
            c.paint(((U - 25.6 - 0.35 * (V * s)) / 1.0) ** 2 + ((V * s - 3.6) / 3.2) ** 2 < 1, 0.62 + 0.25 * (V > 0), L["trim"])
        disc(c, 29, 0, 1.6, L["trim"], 0.7)
        disc(c, 0.2, 0, 1.3, L["trim"], 0.6)
    elif name == "adamant":
        grip(c, -0.2, end, "knot", 1.2)
        mid = arc(c, 28, 0.032, 15.6, 2.9, -0.06, taper=0.95)
        for v0, h in ((-9.5, 3.0), (-5, 3.6), (5, 3.6), (9.5, 3.0)):
            c.paint((np.abs(V - v0) < 1.5 * (1 - (U - 28 + 0.032 * v0 * v0) / h)) & (U > 28 - 0.032 * v0 * v0), 0.7, L["trim"])
        c.paint((np.abs(U - mid - 0.6 * np.sin(V * 1.9)) < 0.45) & (np.abs(V) < 11.5), 0.9, ramp("000000 ff3b30 ff6a3a ffb36b"), outline=False)
        c.paint(np.hypot(U - 28, V) < 2.4, 0.6 + 0.25 * (V > 0), L["trim"])
        spark(c, [(28.4, 0.8), (28.4, -0.8)])
    else:
        grip(c, 0, 26.6, "ring")
        for s in (1, -1):
            for v0, h, w in ((5.4, 3.6, 2.3), (11.4, 3.2, 1.8)):
                p, q = (V * s - v0) + (U - 27.6 + 0.045 * v0 * v0) * 0.0, U - 28.6 + 0.045 * v0 * v0 + 0.5 * (V * s - v0)
                c.paint(np.abs(p) / h + np.abs(q) / w < 1, 0.5 + 0.3 * (q > 0) + 0.12 * (s > 0), L["main"] if v0 < 8 else L["trim"])
        for r1, r2 in ((4.4, 1.3), (1.3, 4.0)):
            c.paint(np.abs(U - 28.8) / r1 + np.abs(V) / r2 < 1, 0.95, L["main"])
        spark(c, [(24.4, 8.8), (24.4, -8.8), (33, 5), (33, -5), (13, 3)])
    return c.outline().image()


def axe(name):
    c = new(name)
    L, U, V = c.look, c.u, c.v
    top = 30.5
    if name == "amber":  # a lump of amber lashed into a branch
        grip(c, -0.5, 32, "knot", 1.2)
        m = poly(U, V, [(21, 0.6), (31, 0.6), (32.6, 5), (30, 9.4), (24.6, 10.2), (20.4, 6)])
        c.paint(m, bevel(m, 0.55, 0.3, 0.3) + 0.2 * (np.hypot(U - 28.4, V - 6) < 1.6), L["main"])
        c.paint(np.hypot(U - 25.4, V - 5) < 1.0, 0.2, L["grip"], outline=False)
        for k in (23, 25.6, 28.2):
            c.paint((np.abs(U - k - 0.4 * V) < 0.7) & (V > -1.6) & (V < 3), 0.65, L["trim"])
        c.paint(((U - 30.6) / 1.4) ** 2 + ((V + 3) / 2.6) ** 2 < 1, 0.6, L["trim"])
    elif name == "silver":  # a bearded axe
        grip(c, 0, top, "ring", ramp_=L["trim"])
        m = poly(U, V, [(26, 0), (30.8, 0), (32.8, 9.6), (28.4, 11.6), (22, 11.2), (17.6, 8.8), (23.4, 5.4)])
        c.paint(m, bevel(m, 0.55, 0.32, 0.25) + 0.2 * (V > 8.6), L["main"])
        c.paint((np.abs(np.hypot(U - 27.2, V - 5.4) - 1.7) < 0.6), 0.6, L["trim"], outline=False)
        c.paint((np.abs(U - 28.4) < 2.6) & (np.abs(V) < 1.9), 0.6 + 0.25 * (V > 0), L["main"])
        disc(c, 28.4, -2.6, 1.3, L["trim"], 0.6)
        disc(c, 0.2, 0, 1.4, L["main"], 0.6)
    elif name == "cobalt":  # a square splitting axe
        grip(c, -0.4, top, "ring", 1.2)
        m = poly(U, V, [(23, -3.6), (31.4, -3.6), (31.4, 6), (33.4, 10.8), (20.6, 10.8), (23, 6)])
        c.paint(m, bevel(m, 0.45, 0.32, 0.25) + 0.3 * (V > 9.2), L["main"])
        c.paint((U > 23.6) & (U < 30.8) & (V > -2) & (V < 2.4), 0.45 + 0.25 * (V > 0.6), L["trim"], outline=False)
        spark(c, [(25, 0.4), (29.4, 0.4), (25, 7), (29.4, 7)])
    elif name == "ruby":  # a crescent of flame
        grip(c, 0, top, "wrap")
        ang = np.arctan2(U - 27, V - 1)
        r = np.hypot(U - 27, V - 1)
        m = (np.abs(ang) < 1.15) & (r < 9.6 + 1.5 * np.sin(ang * 6)) & (r > 2.2 + 3.0 * np.abs(ang))
        c.paint(m, 0.45 + 0.3 * (r > 7.4) + 0.16 * (ang > 0.1) - 0.14 * (r < 4.4), L["main"])
        c.paint((np.abs(r - 6) < 0.5) & (np.abs(ang) < 0.8), 0.75, L["trim"], outline=False)
        c.paint((np.abs(U - 27) < 3) & (np.abs(V) < 2), 0.55 + 0.3 * (V > 0), L["trim"])
        c.paint(poly(U, V, [(25.4, -1), (28.6, -1), (27.6, -6.6)]), 0.55, L["trim"])
        disc(c, 27, 0, 1.2, L["main"], 0.65)
        disc(c, 0.2, 0, 1.4, L["trim"], 0.6)
        spark(c, [(35.4, 6.4), (18.6, 9), (31, 13)])
    elif name == "sapphire":  # a shark's fin
        grip(c, 0, top, "ring")
        m = poly(U, V, [(22, 0), (31.8, 0), (33, 3.6), (30.6, 8.2), (25, 12.4), (18.2, 13.6), (22.6, 8.8), (23.4, 4)])
        c.paint(m, bevel(m, 0.5, 0.35, 0.25), L["main"])
        for k in (3.4, 5.8, 8.2):
            c.paint(m & (np.abs(V - k - 0.7 * np.sin(U * 0.9)) < 0.42), 0.88, L["main"], outline=False)
        c.paint(m & (U + 0.75 * V > 33.8), 0.85, L["trim"], outline=False)
        c.paint((np.abs(U - 27) < 2.8) & (np.abs(V) < 1.6), 0.6 + 0.25 * (V > 0), L["trim"])
        disc(c, 27, -2.6, 1.3, L["trim"], 0.7)
        spark(c, [(16, 10.4), (33.6, 7.6)])
    elif name == "titanium":  # an energy axe
        grip(c, -0.6, top + 1, "ring", 1.2)
        m = poly(U, V, [(24, 0), (31, 0), (34, 5.6), (34, 9), (30.6, 11.4), (23.4, 11.4), (19.8, 8.4), (22.4, 5.4)])
        c.paint(m, bevel(m, 0.45, 0.3, 0.22), L["main"])
        c.paint(m & (V > 8.9), 0.55 + 0.3 * (V > 10.2), L["trim"], outline=False)
        c.paint(m & (np.abs(U - 27.4) < 0.5) & (V > 2.6) & (V < 8), 0.0, L["grip"], outline=False)
        c.paint((np.abs(U - 27.6) < 3.4) & (np.abs(V) < 2), 0.4 + 0.3 * (V > 0.5), L["grip"])
        spark(c, [(26.2, 0), (29, 0)])
    elif name == "mythril":  # two leaves
        grip(c, 0, top + 1, "wrap")
        for s, k in ((1, 1.0), (-1, 0.62)):
            p, q = (V * s) / k, (U - 27.4) / k
            m = (p > 0.6) & (p < 11.4) & (np.abs(q - 0.12 * p) < 5.4 * np.sin(np.clip(p / 11.6, 0, 1) ** 1.35 * np.pi) ** 0.8)
            c.paint(m, 0.5 + 0.3 * (q > 0.6) + 0.2 * (p > 9) + 0.1 * (s > 0) - 0.1 * (q < -2), L["main"])
            c.paint(m & (np.abs(q - 0.12 * p) < 0.42 / k) & (p < 9.6), 0.95, L["main"], outline=False)
            c.paint(m & (np.abs(((np.abs(q - 0.12 * p) * 1.1 - p) % 3.4) - 1.7) < 0.36) & (p > 2.4) & (p < 9), 0.2, L["main"], outline=False)
        c.paint((np.abs(U - 27.4) < 2.4) & (np.abs(V) < 1.7), 0.65 + 0.25 * (V > 0), L["trim"])
        disc(c, 0.2, 0, 1.3, L["trim"], 0.6)
    elif name == "adamant":  # a double battle axe with spikes
        grip(c, -0.2, 34, "knot", 1.2)
        for s in (1, -1):
            r, ang = np.hypot(U - 27, V * s - 1), np.arctan2(U - 27, V * s - 1)
            m = (np.abs(ang) < 1.1) & (r < 9.4 - 1.4 * (np.abs(np.sin(ang * 4.5)) > 0.8)) & (r > 1.6 + 3.4 * np.abs(ang))
            c.paint(m, 0.38 + 0.4 * (r > 7.5) + 0.14 * (ang * 1 > 0) + 0.08 * (s > 0), L["main"])
            c.paint(m & (np.abs(ang - 0.35 * np.sin(r * 1.2)) < 0.09), 0.9, ramp("000000 ff3b30 ff6a3a ffb36b"), outline=False)
        c.paint(poly(U, V, [(29, -1.8), (29, 1.8), (36.6, 0)]), 0.65 + 0.25 * (V > 0), L["trim"])
        c.paint(np.hypot(U - 27, V) < 2.4, 0.6 + 0.25 * (V > 0), L["trim"])
        spark(c, [(27.4, 0.8), (27.4, -0.8)])
    else:  # astral: a crescent moon
        grip(c, 0, 29, "ring")
        r1, r2 = np.hypot(U - 27, V - 3.4), np.hypot(U - 27.6, V + 0.6)
        m = (r1 < 8.6) & (r2 > 6.9)
        c.paint(m, 0.5 + 0.3 * (r1 > 6.6) + 0.15 * (U > 27), L["main"])
        c.paint(m & (np.hypot(U - 24.4, V - 9.4) < 1.2), 0.3, L["main"], outline=False)
        c.paint(m & (np.hypot(U - 30, V - 9.2) < 0.9), 0.3, L["main"], outline=False)
        for a, b in ((4.0, 1.2), (1.2, 4.0)):
            c.paint(np.abs(U - 27.4) / a + np.abs(V - 1.6) / b < 1, 0.8, L["trim"])
        spark(c, [(31.6, 4), (23, 4.4), (34.4, -3), (28, -5), (20.4, -3.4)])
    return c.outline().image()


def shovel(name):
    c = new(name)
    L, U, V = c.look, c.u, c.v
    if name == "amber":
        grip(c, -0.5, 24, "knot", 1.2)
        m = ((U - 29.4) / 6.6) ** 2 + (V / 4.9) ** 2 < 1
        c.paint(m, 0.5 + 0.3 * (V > 1.4) - 0.2 * (V < -2) + 0.25 * (np.hypot(U - 31, V - 2) < 1.3), L["main"])
        c.paint(np.hypot(U - 28.4, V + 0.8) < 1.0, 0.2, L["grip"], outline=False)
        for k in (21.6, 24.2):
            c.paint((np.abs(U - k - 0.4 * V) < 0.75) & (np.abs(V) < 2.4), 0.65, L["trim"])
    elif name == "silver":
        grip(c, 0, 25, "ring", ramp_=L["trim"])
        m = (U > 23.4) & (U < 37) & (np.abs(V) < 4.9 * np.sqrt(np.clip(1 - ((U - 27) / 10) ** 2, 0, 1)) * smooth(U, 21, 25))
        c.paint(m, 0.5 + 0.35 * (V > 2.6) - 0.15 * (V < -2.6) + 0.35 * (np.abs(V) < 0.4), L["main"])
        disc(c, 23, 0, 1.9, L["main"], 0.62)
        disc(c, 23, 0, 0.9, L["trim"], 0.65)
        c.paint((np.abs(U - 0.6) < 0.9) & (np.abs(V) < 3.6), 0.6 + 0.3 * (V > 0), L["main"])
    elif name == "cobalt":
        grip(c, 1, 25, "ring", 1.2)
        m = (U > 24) & (U < 36) & (np.abs(V) < 4.7)
        c.paint(m, bevel(m, 0.45, 0.35, 0.25), L["main"])
        for k in (-2.2, 0.2, 2.6):
            c.paint(m & (np.abs(V - k) < 0.42) & (U > 27) & (U < 34), 0.12, L["main"], outline=False)
        c.paint((np.abs(U - 24) < 1.5) & (np.abs(V) < 3), 0.5 + 0.3 * (V > 0), L["trim"])
        spark(c, [(24, 1.8), (24, -1.8)])
        c.paint((np.abs(U - 0.4) < 1.1) & (np.abs(V) < 3.2), 0.5 + 0.3 * (V > 0), L["trim"])
    elif name == "ruby":
        grip(c, 0, 25, "wrap")
        h = 5.0 * np.sin(np.clip((38.6 - U) / 15.6, 0, 1) ** 0.9 * np.pi * 0.82) + 0.7 * np.sin(U * 1.5)
        m = (U > 23) & (U < 38) & (np.abs(V) < h)
        c.paint(m, 0.45 + 0.3 * (V > h * 0.45) - 0.12 * (V < -h * 0.5) + 0.2 * smooth(U, 26, 38), L["main"])
        c.paint(m & (np.abs(V - 0.5 * np.sin(U)) < 0.45) & (U < 35), 0.8, L["trim"], outline=False)
        c.paint((np.abs(U - 23.4 - 0.12 * V * V) < 1) & (np.abs(V) < 4), 0.55 + 0.3 * (V > 0), L["trim"])
        disc(c, 0.2, 0, 1.4, L["trim"], 0.6)
        spark(c, [(36, 4.6), (37.4, -3)])
    elif name == "sapphire":  # a scallop shell
        grip(c, 0, 24, "ring")
        r, ang = np.hypot(U - 23.4, V), np.arctan2(V, U - 23.4)
        m = (np.abs(ang) < 0.72) & (r < 12.4 + 0.8 * np.cos(ang * 14)) & (r > 1)
        c.paint(m, 0.6 + 0.2 * (V > 2) - 0.12 * (V < -3) + 0.15 * (r > 10.6), L["main"])
        c.paint(m & (np.abs(np.sin(ang * 7)) > 0.93) & (r < 11), 0.12, L["main"], outline=False)
        c.paint(m & (np.abs(r - 8) < 0.45), 0.92, L["main"], outline=False)
        disc(c, 23.4, 0, 1.9, L["trim"], 0.65)
        disc(c, 0.2, 0, 1.5, L["trim"], 0.62)
    elif name == "titanium":
        grip(c, -0.6, 25, "ring", 1.2)
        m = poly(U, V, [(23, -2), (26.4, -5), (33, -5), (38.4, 0), (33, 5), (26.4, 5), (23, 2)])
        c.paint(m, bevel(m, 0.48, 0.32, 0.24), L["main"])
        for s in (1, -1):
            c.paint(m & (np.abs(V * s - 2.4) < 0.45) & (U > 26) & (U < 33), 0.7, L["trim"], outline=False)
        c.paint((np.abs(U - 23.4) < 1.6) & (np.abs(V) < 2.6), 0.4 + 0.3 * (V > 0), L["grip"])
        spark(c, [(23.4, 0)])
    elif name == "mythril":
        grip(c, 0, 25, "wrap")
        h = 5.2 * np.sin(np.clip((U - 22.4) / 16, 0, 1) ** 0.75 * np.pi)
        m = (U > 23) & (U < 38.4) & (np.abs(V) < h)
        c.paint(m, 0.5 + 0.32 * (V > h * 0.5) - 0.1 * (V < -h * 0.5), L["main"])
        c.paint(m & (np.abs(V) < 0.4), 0.95, L["main"], outline=False)
        c.paint(m & (np.abs(((U - np.abs(V) * 1.1) % 3.6) - 1.8) < 0.38) & (np.abs(V) > 0.5), 0.2, L["main"], outline=False)
        for s in (1, -1):
            c.paint((np.abs(np.hypot(U - 22.6, V * s - 2.4) - 1.7) < 0.7) & (U < 23.4), 0.7, L["trim"])
        disc(c, 0.2, 0, 1.3, L["trim"], 0.6)
    elif name == "adamant":  # a clawed spade
        grip(c, -0.2, 25, "knot", 1.2)
        c.paint((U > 23.6) & (U < 31) & (np.abs(V) < 5.4), 0.4 + 0.3 * (V > 3) - 0.1 * (V < -3), L["main"])
        for k in (-4.2, 0, 4.2):
            c.paint((np.abs(V - k * (1 - 0.03 * (U - 30))) < 1.7 * (1 - (U - 30) / (8.4 if k == 0 else 6.6))) & (U > 30), 0.65 + 0.25 * (V > k), L["trim"])
        c.paint((np.abs(V - 1.6 * np.sin(U * 1.3)) < 0.45) & (U > 24.6) & (U < 30.6), 0.9, ramp("000000 ff3b30 ff6a3a ffb36b"), outline=False)
        c.paint(np.hypot(U - 23.2, V) < 2.1, 0.6 + 0.25 * (V > 0), L["trim"])
    else:
        grip(c, 0, 23, "ring")
        d = np.abs(U - 30.4) / np.where(U > 30.4, 7.4, 6.4) + np.abs(V) / 4.8
        c.paint(d < 1, 0.42 + 0.32 * (V > 0.3) + 0.24 * (np.abs(V) < 0.4) + 0.12 * (U > 30.4), L["main"])
        c.paint((d < 1) & (d > 0.72) & (U > 30.4), 0.75, L["trim"], outline=False)
        for a, b in ((3.2, 1.1), (1.1, 3.2)):
            c.paint(np.abs(U - 23) / a + np.abs(V) / b < 1, 0.85, L["trim"])
        spark(c, [(35, 5), (35, -5), (27, 6.4), (27, -6.4)])
    return c.outline().image()


def hoe(name):
    c = new(name)
    L, U, V = c.look, c.u, c.v
    st = {"amber": "knot", "silver": "ring", "cobalt": "ring", "ruby": "wrap", "sapphire": "ring", "titanium": "ring", "mythril": "wrap", "adamant": "knot", "astral": "ring"}[name]
    grip(c, 0, 30.4, st, 1.2 if name in ("cobalt", "titanium", "adamant") else 0.8, L["trim"] if name == "silver" else None)
    if name in ("mythril", "adamant", "astral"):  # a sickle, a scythe and a comet's tail
        reach = {"mythril": 14, "adamant": 16.4, "astral": 15}[name]
        t = np.clip(V / reach, 0, 1)
        mid = 29.6 - 9.5 * t ** 1.7 - (3 if name == "adamant" else 0) * t ** 3
        th = {"mythril": 2.0, "adamant": 3.0, "astral": 2.2}[name] * np.sin(np.clip(1 - t * 0.98, 0, 1) * np.pi * 0.62)
        m = (V > -1) & (V < reach) & (np.abs(U - mid) < th)
        c.paint(m, 0.45 + 0.35 * (U - mid < -th * 0.35) + 0.12 * (U - mid > th * 0.4), L["main"])
        if name == "adamant":
            c.paint(m & (np.abs(U - mid - 0.5 * np.sin(V * 1.6) - 0.6) < 0.45) & (V < 12), 0.9, ramp("000000 ff3b30 ff6a3a ffb36b"), outline=False)
            c.paint(poly(U, V, [(28, -1), (31, -1), (30.4, -6.6)]), 0.6, L["trim"])
            c.paint(np.hypot(U - 29.4, V) < 2.2, 0.6 + 0.25 * (V > 0), L["trim"])
        elif name == "mythril":
            c.paint(m & (np.abs(U - mid) < 0.4) & (V > 1), 0.95, L["main"], outline=False)
            c.paint((np.abs(np.hypot(U - 29, V + 2.4) - 1.7) < 0.7), 0.7, L["trim"])
            disc(c, 29.2, 0, 1.5, L["trim"], 0.7)
        else:
            c.paint(m & (V > 7), 0.75, L["trim"], outline=False)
            for a, b in ((3.8, 1.2), (1.2, 3.8)):
                c.paint(np.abs(U - 29.6) / a + np.abs(V) / b < 1, 0.95, L["main"])
            spark(c, [(22, 7.4), (17.6, 9.4), (26, 9.6), (21.4, 13.6)])
    else:
        head = {"amber": [(25, 0), (30, 0), (31, 5), (27.6, 10.4), (20.6, 13), (24.6, 8), (26, 4)],
                "silver": [(26.4, 0), (30.4, 0), (30.8, 6), (28.4, 11.8), (22, 13.4), (24.6, 9.4), (26.6, 5)],
                "cobalt": [(25.4, -2.6), (30.8, -2.6), (30.8, 8.4), (28.4, 12), (20, 12), (20, 9.4), (25.4, 7.4)],
                "ruby": [(26, 0), (30.6, 0), (32.6, 4), (30, 8), (31, 11), (24, 13.4), (19, 12), (24.6, 9.6), (25, 5.4)],
                "sapphire": [(26, 0), (30.4, 0), (31.4, 6), (28.8, 12), (22, 14), (17.4, 11.6), (18.4, 9.6), (22.4, 11), (26, 8.4), (27, 4)],
                "titanium": [(25.6, 0), (31, 0), (31, 9), (27, 13), (19, 13), (21.4, 10.2), (25.6, 9)]}[name]
        m = poly(U, V, head)
        c.paint(m, bevel(m, 0.5, 0.32, 0.25), L["main"])
        if name == "amber":
            for k in (26.4, 29):
                c.paint((np.abs(U - k - 0.4 * V) < 0.75) & (np.abs(V) < 2.2), 0.65, L["trim"])
            c.paint(((U - 27) / 2.6) ** 2 + ((V + 3) / 1.4) ** 2 < 1, 0.6, L["trim"])
        elif name == "silver":
            c.paint(m & (np.abs(V - 7) < 0.5), 0.55, L["trim"], outline=False)
            disc(c, 28.4, 0, 1.9, L["main"], 0.62); disc(c, 28.4, 0, 0.9, L["trim"], 0.65); disc(c, 0.2, 0, 1.4, L["main"], 0.6)
        elif name == "cobalt":
            c.paint((np.abs(U - 28) < 2.4) & (np.abs(V) < 2.2), 0.5 + 0.3 * (V > 0), L["trim"]); spark(c, [(28, 1.2), (28, -1.2), (28, 6)])
        elif name == "ruby":
            c.paint(m & (np.abs(U - 28.4 + 0.045 * V * V - 0.5 * np.sin(V)) < 0.45) & (V > 1), 0.8, L["trim"], outline=False)
            disc(c, 28.4, 0, 2, L["trim"], 0.6); disc(c, 28.4, 0, 1, L["main"], 0.65); spark(c, [(33.6, 8), (17, 14)])
        elif name == "sapphire":
            c.paint(m & (np.abs(U - 29.4 + 0.03 * V * V) < 0.5) & (V > 1), 0.9, L["trim"], outline=False)
            disc(c, 28.4, 0, 1.8, L["trim"], 0.65); disc(c, 0.2, 0, 1.5, L["trim"], 0.62)
        else:
            c.paint(m & (np.abs(U - 29.4) < 0.5) & (V > 2.4) & (V < 9), 0.7, L["trim"], outline=False)
            c.paint((np.abs(U - 28.4) < 2.4) & (np.abs(V) < 1.8), 0.4 + 0.3 * (V > 0), L["grip"]); spark(c, [(28.4, 0)])
    return c.outline().image()


KINDS = {"sword": sword, "pickaxe": pickaxe, "axe": axe, "shovel": shovel, "hoe": hoe}

if __name__ == "__main__":
    import sys
    from PIL import Image
    s = 4
    names = list(LOOK)
    sheet = Image.new("RGBA", (len(names) * (32 * s + 6), len(KINDS) * (32 * s + 6)), (96, 100, 106, 255))
    for i, n in enumerate(names):
        for j, (k, f) in enumerate(KINDS.items()):
            sheet.alpha_composite(f(n).resize((32 * s, 32 * s), Image.NEAREST), (i * (32 * s + 6), j * (32 * s + 6)))
    sheet.save(sys.argv[1])
