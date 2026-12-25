"""Worn armour (128x64, twice the game's detail) and helmets built of boxes: every ore dresses its own way."""
import numpy as np
from PIL import Image

from draw import Canvas, bevel, edge, poly, ramp, smooth
from gear import LOOK
from model import Model, moving
from stones import FIRE

BONE = ramp("3a2f28 75654f ae9d7d dccfae fbf4dc")
SKY = ramp("0a0620 120a34 1c1150 2b1c78 4a2fae")
HOT = ramp("4a1503 e85d10 ff9434 ffd68a fff4d8")


def stuff(c, name, shift=0.0, seed=0):
    """What the whole piece is made of."""
    L, X, Y = LOOK[name], c.x, c.y
    allm = np.ones(X.shape, bool)
    M = L["main"]
    if name == "amber":
        c.paint(allm, (0.5 + 0.22 * np.sin(X * 1.35 + 1.1 * np.sin(Y * .33 + seed)) + shift).clip(.05, .95), L["grip"], outline=False)
        c.paint((np.sin(X * 2.7 + 2 * np.sin(Y * .21 + seed)) > .93), 0.08, L["grip"], outline=False)
    elif name == "silver":
        c.paint(allm, (0.66 + 0.16 * np.sin(X / c.w * np.pi * 2 + .9) + shift).clip(.1, .95), M, outline=False)
    elif name == "cobalt":
        c.paint(allm, (0.45 + 0.16 * (Y % 8 < 2) + shift).clip(.05, .95), M, outline=False)
        c.paint(Y % 8 == 7, 0.02, M, outline=False)
        for y in range(4, c.h, 8):
            for x in (1, c.w - 2):
                c.dot(x, y, L["trim"][4])
    elif name == "ruby":
        c.paint(allm, (0.4 + 0.2 * np.sin(X * .8 + .5) + 0.1 * (Y / c.h) + shift).clip(.05, .8), M, outline=False)
    elif name == "sapphire":
        px, py = (X + np.where(np.floor(Y / 3) % 2 == 0, 0, 2)) % 4, Y % 3
        rim = np.array([[.2, .8, .8, .2], [.32, .55, .5, .32], [.62, .18, .18, .62]])
        c.paint(allm, (rim[py.astype(int), px.astype(int)] + shift).clip(.02, .95), M, outline=False)
    elif name == "titanium":
        c.paint(allm, (0.35 + 0.2 * (X % 3 == 1) + shift).clip(.05, .9), L["grip"], outline=False)
    elif name == "mythril":
        c.paint(allm, (np.where((X + Y) % 2 == 0, 0.62, 0.3) + 0.12 * (Y % 4 == 0) + shift).clip(.02, .95), M, outline=False)
    elif name == "adamant":
        c.paint(allm, (0.3 + 0.16 * (np.sin(X * 1.1 + seed) * np.sin(Y * .9) > .1) + shift).clip(.02, .9), M, outline=False)
    else:
        c.paint(allm, (0.4 + 0.3 * np.sin(X * .35 + Y * .22 + seed) + shift).clip(.02, .95), SKY, outline=False)
        rng = np.random.default_rng(seed + c.w * 7 + c.h)
        for _ in range(c.w * c.h // 26):
            x, y = rng.integers(c.w), rng.integers(c.h)
            c.dot(x, y, [M[6], M[4], L["glow"][0]][rng.integers(3)])


def plate(c, pts, ramp_, base=0.5, both=True, lit=0.34, dark=0.28):
    """A bevelled plate; `both` repeats it on the other side of the middle."""
    X, Y = c.x + .5, c.y + .5
    m = poly(X, Y, pts)
    if both:
        m = m | poly(c.w - X, Y, pts)
    c.paint(m, bevel(m, base, lit, dark), ramp_, outline=False)
    ring = np.pad(m, 1); ring = (ring[:-2, 1:-1] | ring[2:, 1:-1] | ring[1:-1, :-2] | ring[1:-1, 2:]) & ~m & (c.a > 0)
    c.rgb[ring] = ramp_[0]
    return m


def star(c, x, y, q, ramp_, tone=0.95):
    a, b = np.abs(c.x + .5 - x), np.abs(c.y + .5 - y)
    for p, r in ((q, q * .34), (q * .34, q)):
        c.paint(a / p + b / r < 1, tone, ramp_, outline=False)


def cut(c, mask):
    c.a[mask] = 0


def chest(name, back=False):
    c = Canvas(16, 24)
    stuff(c, name, -0.06 if back else 0)
    L, X, Y = LOOK[name], c.x + .5, c.y + .5
    M, T, G = L["main"], L["trim"], L["glow"][0]
    d = np.abs(X - 8)
    if name == "amber":
        vine = np.abs(X - 8 - 5.2 * np.sin(Y * .42 + (2 if back else 0))) < 1
        c.paint(vine, 0.45 + 0.35 * (Y % 4 < 2), T, outline=False)
        if not back:
            for x, y, a, b in ((8, 8.4, 3, 3.6), (3.4, 15, 1.7, 2), (12.6, 15, 1.7, 2)):
                r = np.hypot((X - x) / a, (Y - y) / b)
                c.paint(r < 1.28, 0.05, L["grip"], outline=False); c.paint(r < 1, 0.7 - 0.4 * smooth(X - x + Y - y, -a, a) + 0.3 * (np.hypot(X - x + a * .3, Y - y + b * .4) < 1), M, outline=False)
        c.paint(Y > 21, 0.45 + 0.3 * (X % 3 < 1), T, outline=False)
        cut(c, (Y < 2) & (d < 3))
    elif name == "silver":
        plate(c, [(0, 1), (7.6, 3), (7.6, 12), (4, 13), (0, 10)], M, 0.62)
        plate(c, [(0, 14), (8, 15.6), (8, 19), (0, 17.4)], M, 0.55); plate(c, [(0, 18.6), (8, 20.4), (8, 24), (0, 23)], M, 0.5)
        c.paint((d < 3) & (Y > 1), 0.35 + 0.25 * (X < 8) - 0.0 * Y, T, outline=False); c.paint((d >= 2) & (d < 3) & (Y > 1), 0.92, M, outline=False)
        if not back:
            c.paint((np.hypot(X - 7.6, Y - 7.4) < 2.7) & (np.hypot(X - 8.9, Y - 6.8) > 2.1), 0.99, M, outline=False)
        cut(c, (Y < 1.5) & (d < 2.6))
    elif name == "cobalt":
        plate(c, [(0.4, 1), (7, 2), (7, 9.6), (1, 9.6)], M, 0.55); plate(c, [(2, 11), (7.4, 11), (7.4, 14.6), (3, 14.6)], M, 0.45)
        c.paint((Y > 16) & (Y < 19), 0.3 + 0.6 * (np.floor((X + Y) / 2) % 2), ramp("201800 2a2208 ffd23e ffe88a"), outline=False)
        c.paint(d < 1, 0.5 + 0.3 * (Y % 4 < 2), T, outline=False)
        if not back:
            for y in (4, 7):
                c.paint((d > 2.6) & (d < 5.6) & (np.abs(Y - y) < .6), 0.08, M, outline=False)
        else:
            plate(c, [(2.4, 3), (6, 3), (6, 14), (2.4, 14)], T, 0.5)
    elif name == "ruby":
        plate(c, [(0, 1), (7.2, 2.4), (6.8, 10), (3, 12), (0, 9)], M, 0.5)
        flame = 23.6 - 7.2 * np.abs(np.sin(X * 0.62 + .4)) - 3.4 * (d < 3)
        c.paint(Y > flame, 0.55 + 0.35 * (Y < flame + 2) - 0.15 * (Y > 22), T, outline=False)
        c.paint((np.abs(Y - 1.6 - 0.5 * (8 - d) * .4) < 1.0), 0.75, T, outline=False)
        if not back:
            r = np.maximum(d * .9 + np.abs(Y - 8.4) * .5, np.abs(Y - 8.4))
            c.paint(r < 3.4, 0.7, T, outline=False); c.paint(r < 2.4, 0.5 + 0.4 * (X + Y < 16), M, outline=False); c.dot(7, 7, M[-1])
        cut(c, (Y < 1.6) & (d < 2.4))
    elif name == "sapphire":
        for x in range(1, 16, 3):
            y = 2.2 + 2.2 * (1 - ((x - 7.5) / 7.5) ** 2)
            c.paint(np.hypot(X - x, Y - y) < 1.25, 0.8, T, outline=False)
        if not back:
            r, ang = np.hypot(X - 8, Y - 12.4), np.arctan2(X - 8, 12.4 - Y)
            c.paint((r < 5.6) & (np.abs(ang) < 1.15), 0.75 + 0.2 * (r > 4.6) - 0.5 * (np.abs(np.sin(ang * 4.1)) > .94), T, outline=False)
        c.paint(np.abs(Y - 19.6 - np.sin(X * .9)) < 1.1, 0.88, T, outline=False); c.paint(Y > 21 + np.sin(X * .9), 0.3 + 0.2 * (X % 4 < 2), M, outline=False)
        cut(c, (Y < 1.4) & (d < 2.6))
    elif name == "titanium":
        plate(c, [(0.4, 0.6), (5.4, 0.6), (7, 4), (6.6, 9), (3, 11), (0.4, 8)], M, 0.62); plate(c, [(1.4, 12.4), (6.4, 11.4), (6.4, 15), (2, 16)], M, 0.5); plate(c, [(2, 17.4), (6.6, 16.4), (6.6, 20), (2.6, 21)], M, 0.45)
        if back:
            plate(c, [(5, 2), (8, 2), (8, 18), (6, 18)], M, 0.4)
            c.paint((d < .9) & (Y > 3) & (Y < 17) & (np.floor(Y / 2) % 2 == 0), 0.6, HOT, outline=False)
        else:
            r = np.hypot(X - 8, Y - 8); c.paint(r < 3.3, 0.1, L["grip"], outline=False); c.paint(r < 2.4, 0.55, HOT, outline=False); c.paint(r < 1.2, 0.99, HOT, outline=False)
            c.paint((np.abs(d - 3.4 - (Y - 9) * .3) < .5) & (Y > 11) & (Y < 21), 0.4, HOT, outline=False)
    elif name == "mythril":
        for y0, q in ((1, .74), (8.6, .66), (15.6, .58)):  # layers of leaf shaped plates
            plate(c, [(0.2, y0), (7.8, y0 + 1), (6.6, y0 + 5.4), (4, y0 + 8.4), (1.2, y0 + 5)], M, q)
            c.paint((np.abs(d - 4) < .5) & (Y > y0 + 1.6) & (Y < y0 + 7), 0.16, M, outline=False)
        c.paint(np.abs(Y - 1.8 - 0.05 * (8 - d) ** 2) < .9, 0.7, T, outline=False)
        if not back:
            c.paint((d / 1.9 + np.abs(Y - 6.6) / 3) < 1, 0.8, T, outline=False); c.paint((d / 1.0 + np.abs(Y - 6.6) / 1.8) < 1, 0.99, M, outline=False)
        cut(c, (Y < 1.6) & (d < 2.2))
    elif name == "adamant":
        for i, y in enumerate((3.4, 7.4, 11.4, 15.2)):  # ribs
            c.paint((np.abs(Y - y - 0.055 * d * d) < 1.15) & (d < 7.4 - i * .7) & (d > .8), 0.45 + 0.35 * (Y < y + 0.055 * d * d), BONE, outline=False)
        c.paint((d < 1.1) & (Y < 18), 0.6 + 0.2 * (Y % 4 < 2), BONE, outline=False)
        c.paint(((np.abs(np.sin(Y * .8 + X * .4)) < .16) & (d > 1.4) & (c.a > 0) & (np.abs(((Y - 3.4) % 4) - 2) < .8)), 0.6, FIRE, outline=False)
        if not back:
            c.paint(np.hypot(X - 8, Y - 5.4) < 2.4, 0.55, FIRE, outline=False); c.paint(np.hypot(X - 8, Y - 5.4) < 1.2, 0.99, FIRE, outline=False)
        c.paint(Y > 20, 0.12 + 0.2 * (X % 4 < 1), M, outline=False)
    else:
        c.paint(np.abs(Y - 1.4 - (8 - d) * .55) < .8, 0.7, T, outline=False)
        c.paint(np.abs(d - 5.6 + (Y - 12) * .12) < .55, 0.55, T, outline=False)
        if not back:
            star(c, 8, 10, 6, M); star(c, 8, 10, 3.4, T)
        else:
            pts = [(3, 5), (7, 8), (12, 6), (13, 12), (8, 15), (4, 19)]
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                for k in np.linspace(0, 1, 12):
                    c.dot(x1 + (x2 - x1) * k, y1 + (y2 - y1) * k, T[2])
            for x, y in pts:
                star(c, x + .5, y + .5, 1.8, M)
        c.paint(Y > 21.4, 0.6 + 0.2 * (X % 4 < 2), T, outline=False)
        cut(c, (Y < 1.6) & (d < 2.2))
    c.rgb[(c.a > 0) & (Y > 23)] *= .8
    return c


def limb(name, part, face, w):
    """An arm, a leg or a boot, one face (`w` pixels across, 24 down)."""
    c = Canvas(w, 24)
    front = face == "front"
    stuff(c, name, {"front": 0.0, "outer": -0.04, "inner": -0.14, "back": -0.1}[face], seed=len(part))
    L, X, Y = LOOK[name], c.x + .5, c.y + .5
    M, T, G = L["main"], L["trim"], L["glow"][0]
    d, mid = np.abs(X - w / 2), w / 2
    if part == "arm":
        if name == "amber":
            for i, y in enumerate((0, 3, 6)):  # a shoulder of leaves
                c.paint((Y >= y) & (Y < y + 4.4 - 1.6 * np.abs(((X + i * 2) % 4) - 2) / 2), 0.35 + 0.18 * i + 0.25 * (((X + i * 2) % 4) < 1), T, outline=False)
            cut(c, (Y > 10) & (Y < 15))
            c.paint((Y >= 15) & (Y < 16) | (Y >= 21) & (Y < 22), 0.7, T, outline=False); c.paint(np.hypot((X - mid) / 1.6, (Y - 18.4) / 2.0) < 1, 0.75, M, outline=False); cut(c, Y > 22)
        elif name == "silver":
            for i, y in enumerate((0, 4, 7.4)):
                plate(c, [(0, y), (w, y), (w, y + 3.4 - i * .4), (mid, y + 4.4), (0, y + 3.4 - i * .4)], M, 0.7 - .08 * i, False)
            c.paint((Y > 11) & (Y < 15), 0.3 + 0.2 * (X % 2 < 1), T, outline=False); plate(c, [(0, 15), (w, 15), (w, 22), (0, 22)], M, 0.6, False); c.paint(np.abs(Y - 16.4) < .6, 0.6, T, outline=False); cut(c, Y > 22)
        elif name == "cobalt":
            plate(c, [(0, 0), (w, 0), (w, 9), (0, 9)], M, 0.6, False); c.paint((Y > 6) & (Y < 8), 0.3 + 0.6 * (np.floor((X + Y) / 2) % 2), ramp("201800 2a2208 ffd23e ffe88a"), outline=False)
            c.paint((np.abs(d - 1.6) < .6) & (Y > 9) & (Y < 15), 0.8, T, outline=False); plate(c, [(0, 15), (w, 15), (w, 23), (0, 23)], T, 0.5, False); c.dot(1, 17, G); c.dot(w - 2, 17, G)
        elif name == "ruby":
            c.paint(Y < 8.4 - 2.4 * np.abs(np.sin(X * .8)), 0.6 + 0.3 * (Y < 2), T, outline=False); c.paint(Y < 5.6 - 1.8 * np.abs(np.sin(X * .8 + .6)), 0.45 + 0.35 * (Y < 1.4), M, outline=False)
            cut(c, (Y > 10) & (Y < 14)); c.paint((Y >= 14) & (Y < 15.4) | (Y >= 20.6) & (Y < 22), 0.72, T, outline=False); c.paint((d + np.abs(Y - 18)) < 2, 0.95, M, outline=False); cut(c, Y > 22)
        elif name == "sapphire":
            c.paint((Y < 7) & (np.hypot((X - mid) * .9, Y - 0) < 6.6), 0.7 + 0.25 * (Y > 5.4) - 0.45 * (np.abs(np.sin((X - mid) * 1.2)) > .92), T, outline=False)
            cut(c, (Y > 11) & (Y < 14)); c.paint(np.abs(Y - 14.8) < .9, 0.85, T, outline=False); c.paint(np.abs(Y - 21 - .8 * np.sin(X)) < .8, 0.9, T, outline=False); cut(c, Y > 22.4)
        elif name == "titanium":
            plate(c, [(0, 0), (w, 0), (w, 6), (w - 2, 8.6), (2, 8.6), (0, 6)], M, 0.66, False); plate(c, [(.6, 14), (w - .6, 14), (w - .6, 22.4), (.6, 22.4)], M, 0.56, False)
            c.paint((d < .8) & (((Y > 2) & (Y < 7)) | ((Y > 15.4) & (Y < 21))), 0.6, HOT, outline=False); c.paint((np.abs(Y - 11.4) < .6), 0.35, HOT, outline=False)
        elif name == "mythril":
            for i, y in enumerate((0, 4)):
                plate(c, [(0, y), (w, y), (w, y + 3), (mid, y + 6.4), (0, y + 3)], M, 0.74 - .1 * i, False)
            c.paint(np.abs(Y - 14.6 - .5 * np.sin(X * 1.6)) < .8, 0.75, T, outline=False); plate(c, [(0, 16), (mid, 14.6), (w, 16), (w, 21), (mid, 22.6), (0, 21)], M, 0.62, False); cut(c, Y > 22.6)
        elif name == "adamant":
            plate(c, [(0, 0), (w, 0), (w, 7), (0, 7)], M, 0.5, False)
            for x in (1.6, w - 1.6) if w == 8 else (mid,):
                c.paint((np.abs(X - x) < 1.5 * (1 - (Y - 1) / 6.4)) & (Y > .6) & (Y < 7), 0.6 + 0.3 * (X < x), BONE, outline=False)
            c.paint(np.abs(Y - 10.4 - 1.2 * np.sin(X * 1.1)) < .6, 0.6, FIRE, outline=False); plate(c, [(0, 14), (w, 14), (w, 22.6), (0, 22.6)], M, 0.4, False)
            for y in (15.6, 18.4, 21):
                c.paint((np.abs(Y - y) < .8), 0.5 + 0.2 * (X < mid), BONE, outline=False)
        else:
            c.paint(Y < 6 - .9 * d, 0.7 + 0.25 * (X < mid), M, outline=False); c.paint((np.abs(Y - 6 + .9 * d) < .7), 0.75, T, outline=False)
            c.paint(np.abs(Y - 15) < .8, 0.7, T, outline=False); star(c, mid, 18.6, 2.6, M); c.paint(np.abs(Y - 22) < .7, 0.6, T, outline=False); cut(c, Y > 22.8)
    elif part == "leg":
        knee = {"amber": M, "silver": M, "cobalt": T, "ruby": T, "sapphire": T, "titanium": M, "mythril": T, "adamant": BONE, "astral": T}[name]
        if name in ("silver", "cobalt", "titanium"):
            plate(c, [(.4, 0), (w - .4, 0), (w - .8, 8), (.8, 8)], M, 0.58, False); plate(c, [(.8, 14), (w - .8, 14), (w - 1, 19), (1, 19)], M, 0.5, False)
        if name == "ruby":
            c.paint(Y > 18 - 4.6 * np.abs(np.sin(X * .8)), 0.6, T, outline=False)
        if name == "adamant":
            c.paint(np.abs(X - mid - 1.4 * np.sin(Y * .7)) < .6, 0.55, FIRE, outline=False)
        if front or face == "outer":
            if name == "sapphire":
                r = np.hypot(X - mid, Y - 12.6); c.paint((r < 3.6) & (Y < 12.8), 0.75 - .4 * (np.abs(np.sin((X - mid) * 1.5)) > .95) + 0.2 * (r > 2.8), T, outline=False)
            elif name == "astral":
                star(c, mid, 11, 3.6, T); star(c, mid, 11, 2, M)
            elif name == "amber":
                c.paint(np.hypot((X - mid) / 2.4, (Y - 11) / 2.8) < 1.3, 0.1, L["grip"], outline=False); c.paint(np.hypot((X - mid) / 2.4, (Y - 11) / 2.8) < 1, 0.72 - .3 * smooth(X + Y - mid - 11, -2, 3), M, outline=False)
            else:
                plate(c, [(mid - 3, 9), (mid, 8), (mid + 3, 9), (mid + 2.4, 13), (mid, 14.6), (mid - 2.4, 13)], knee, 0.62, False)
        if name == "titanium":
            c.paint((d < .7) & (Y > 1.6) & (Y < 7), 0.55, HOT, outline=False)
        if name == "mythril" and front:
            c.paint(np.abs(d - 2.6 + .1 * Y) < .5, 0.72, T, outline=False)
        cut(c, Y > 20)
    else:  # boots
        top = {"amber": 13, "silver": 11, "cobalt": 14, "ruby": 12, "sapphire": 13, "titanium": 12, "mythril": 11, "adamant": 12, "astral": 13}[name]
        rim = {"adamant": BONE, "titanium": M, "cobalt": T}.get(name, T)
        c.paint((Y >= top) & (Y < top + 2.4 + (.9 * np.cos(X * 1.6) if name in ("ruby", "sapphire", "mythril", "amber") else 0)), 0.62 + 0.25 * (Y < top + 1), rim, outline=False)
        if name in ("silver", "cobalt", "titanium", "mythril"):
            plate(c, [(.4, top + 3), (w - .4, top + 3), (w - .4, 21), (.4, 21)], M, 0.58, False)
        sole = Y > 21.6
        c.paint(sole, 0.16 + 0.2 * (Y < 22.6), L["grip"], outline=False)
        if front:
            toe = {"cobalt": ramp("201800 a87a0a ffd23e ffe88a"), "adamant": BONE}.get(name, M)
            c.paint((Y > 18.4) & (Y < 21.8) & (d < 3.2), 0.65 + 0.2 * (Y < 19.6), toe, outline=False)
            if name == "astral":
                star(c, mid, 18, 2.8, M)
            if name == "titanium":
                c.paint((d < .8) & (Y > 15) & (Y < 21), 0.6, HOT, outline=False)
        elif name in ("sapphire", "mythril") and face == "outer":
            c.paint((np.abs(X - mid - (Y - 17) * .5) < 1.2) & (Y > 14) & (Y < 21), 0.8, T, outline=False)
        cut(c, Y < top)
    return c


def belt(name, w, front):
    c = Canvas(w, 24)
    stuff(c, name, -0.05)
    L, X, Y = LOOK[name], c.x + .5, c.y + .5
    T = {"adamant": BONE, "titanium": L["grip"]}.get(name, L["trim"])
    c.paint((Y > 15) & (Y < 19), 0.45 + 0.3 * (Y < 16.4), T, outline=False)
    if front and w == 16:
        c.paint(np.maximum(np.abs(X - 8), np.abs(Y - 17)) < 2.6, 0.12, T, outline=False)
        c.paint(np.abs(X - 8) + np.abs(Y - 17) < 2.8, 0.75, HOT if name == "titanium" else FIRE if name == "adamant" else L["main"], outline=False)
    cut(c, Y < 14)
    return c


def worn(name):
    """The two pictures of the worn suit: (helmetless chest, arms and boots), (waist and legs)."""
    body, legs = Image.new("RGBA", (128, 64)), Image.new("RGBA", (128, 64))
    put = lambda im, c, x, y: im.paste(c.image(), (x * 2, y * 2))
    flat = lambda w, h, s=0.0: (lambda c: (stuff(c, name, s), c)[1])(Canvas(w * 2, h * 2))
    put(body, chest(name), 20, 20); put(body, chest(name, True), 32, 20)
    for x, w in ((16, 4), (28, 4)):
        c = flat(4, 12, -0.12); c.a[-1:, :] = 1; put(body, c, x, 20)
    put(body, flat(8, 4, .1), 20, 16); put(body, flat(8, 4, -.2), 28, 16)
    for face, x in (("outer", 40), ("front", 44), ("inner", 48), ("back", 52)):
        put(body, limb(name, "arm", face, 8), x, 20)
    top = Canvas(8, 8); stuff(top, name, .12); tone = {"adamant": BONE, "astral": LOOK[name]["main"]}.get(name, LOOK[name]["trim"] if name in ("amber", "ruby", "sapphire") else LOOK[name]["main"])
    m = np.maximum(np.abs(top.x - 3.5), np.abs(top.y - 3.5)) < 3; top.paint(m, bevel(m, .6), tone, outline=False); put(body, top, 44, 16)
    for face, x in (("outer", 0), ("front", 4), ("inner", 8), ("back", 12)):
        put(body, limb(name, "boot", face, 8), x, 20); put(legs, limb(name, "leg", face, 8), x, 20)
    sole = Canvas(8, 8); sole.paint(sole.a == 0, 0.2, LOOK[name]["grip"], outline=False); put(body, sole, 8, 16); put(legs, flat(4, 4), 4, 16)
    for x, w in ((16, 4), (20, 8), (28, 4), (32, 8)):
        put(legs, belt(name, w * 2, x == 20), x, 20)
    return body, legs


# ------------------------------------------------------------------ helmets: one unit is one pixel of the player
def skin(name):
    """Paints a box's face by its material's name."""
    L = LOOK[name]
    table = {"main": L["main"], "trim": L["trim"], "grip": L["grip"], "bone": BONE, "fire": FIRE, "hot": HOT, "leaf": ramp("142e12 27501f 3f7a2c 66a83e 9ed45c"),
             "lamp": ramp("8a5a00 ffc42e ffe27a fff6cf ffffff"), "cloth": ramp("101a4d 1f3490 3a5fd6 74a0ff c4dcff")}

    def paint(mat, f, w, h, who):
        c = Canvas(max(w, 1), max(h, 1))
        X, Y = c.x, c.y
        allm = np.ones(X.shape, bool)
        base = {"up": .16, "down": -.18}.get(f, 0)
        if mat == "stuff":
            stuff(c, name, base, seed=len(who))
        elif mat == "sky":
            stuff(c, "astral", base, seed=len(who))
        elif mat in ("fire", "hot", "lamp"):
            c.paint(allm, (0.5 + 0.4 * np.exp(-((X - w / 2 + .5) / max(w / 3, 1)) ** 2 - ((Y - h / 2 + .5) / max(h / 3, 1)) ** 2)).clip(0, .99), table[mat], outline=False)
        else:
            c.paint(allm, (0.52 + base + 0.12 * (1 - Y / max(h - 1, 1)) + 0.05 * (X % 2)).clip(.02, .95), table[mat], outline=False)
        if mat not in ("fire", "hot", "lamp") and w > 2 and h > 2:
            r = table.get(mat, table["trim"] if mat == "sky" else L["grip"] if name in ("amber", "titanium") else L["main"])
            hi, lo = edge(allm)
            c.paint(lo, (.22 + base / 2), r, outline=False); c.paint(hi & ~lo, (.86 + base / 2), r, outline=False)
        elif w > 1 and h > 1 and mat not in ("fire", "hot", "lamp"):
            c.rgb[-1, :] *= .72; c.rgb[0, :] = np.minimum(c.rgb[0, :] * 1.18, 255)
        return np.dstack([c.rgb, c.a * 255])
    return paint


def helmet(name):
    m = Model(2, 128)
    lo, hi = 3.3, 12.7

    def shell(mat="stuff", front=9.6, side=5.4, back=4.6, cheek=None):
        m.box("top", (lo, 12, lo), (hi, 13, hi), mat)
        m.box("back", (lo, back, 12), (hi, 12, hi), mat)
        m.mirror("side", (lo, side, 5.4), (4.1, 12, 12), mat)
        m.box("brow", (lo, front, lo), (hi, 12, 4.1), mat)
        m.mirror("temple", (lo, cheek or front, 4.1), (4.1, 12, 5.4), mat)

    if name == "amber":  # a crown of wood with antlers in leaf
        shell(front=10.6, side=8.6, back=7.4)
        m.box("gem", (6.9, 9.4, 2.5), (9.1, 12.2, 3.5), "main")
        m.box("band", (3, 10.4, 3), (13, 11.2, 13), "leaf", skip=("up", "down"))
        m.mirror("horn1", (2.2, 11.6, 7), (3.4, 16, 8.2), "grip", (-28, "z", (2.8, 11.6, 7.6)))
        m.mirror("horn2", (-0.6, 15, 7), (0.5, 20, 8.1), "grip", (-6, "z", (0, 15, 7.6)))
        m.mirror("horn3", (-3.4, 16.8, 7.1), (0.1, 17.8, 8.0), "grip", (18, "z", (0, 17.2, 7.6)))
        m.mirror("horn4", (0.2, 18, 7.1), (1.1, 21.4, 8.0), "grip", (-38, "z", (0.6, 18, 7.6)))
        m.mirror("leaf1", (-3.8, 17.8, 6.6), (-1.6, 19.4, 8.6), "leaf"); m.mirror("leaf2", (-1.6, 19.4, 6.7), (0.8, 21, 8.5), "leaf"); m.mirror("leaf3", (1.6, 20.2, 6.8), (3.4, 21.8, 8.4), "leaf")
        m.mirror("bud", (-2.4, 14.8, 7), (-1.2, 16.4, 8.2), "main")
    elif name == "silver":  # a winged helm with a blue crest
        shell(front=9.8, side=4.6, back=4, cheek=5.2)
        m.box("nose", (7.3, 6.4, 2.7), (8.7, 12.4, 3.6), "main"); m.box("ring", (3, 11, 3), (13, 12, 13), "trim", skip=("up", "down"))
        m.box("crest1", (7.3, 13, 3.6), (8.7, 15.4, 9), "cloth"); m.box("crest2", (7.3, 12, 9), (8.7, 15, 13.6), "cloth"); m.box("crest3", (7.3, 6.4, 13), (8.7, 12, 14.8), "cloth")
        for i, (a, b, d) in enumerate(((15.6, 9.6, 5.0), (14, 8.2, 3.6), (12.4, 6.8, 2.4))):
            m.mirror(f"wing{i}", (2.2, b, 7.4 + i), (3, a, 9.0 + i + d * .6), "main", (-24 + i * 4, "x", (2.6, b, 7.6 + i)))
        m.mirror("boss", (2.4, 8.4, 6.6), (3.3, 10.4, 8.6), "trim")
    elif name == "cobalt":  # a miner's hard hat with a lamp
        m.box("top", (3.6, 12.6, 3.6), (12.4, 14, 12.4), "stuff"); m.box("dome", (3, 9.8, 3), (13, 12.6, 13), "main"); m.box("brim", (2.4, 9, 1.2), (13.6, 9.8, 13.6), "trim")
        m.box("ridge", (7, 14, 3.8), (9, 14.8, 12.6), "main"); m.box("lampbox", (6, 10.4, 1.8), (10, 13.8, 3), "trim"); m.box("lamp", (6.7, 11, 1.1), (9.3, 13.2, 1.8), "lamp")
        m.mirror("ear", (1.9, 5.4, 6.4), (3.4, 9.6, 10), "trim"); m.mirror("pad", (1.4, 6.2, 7.2), (1.9, 8.8, 9.2), "lamp"); m.box("neck", (3.6, 5, 12.4), (12.4, 9, 13.2), "stuff")
    elif name == "ruby":  # a crown of fire
        shell(front=10, side=6.2, back=4.8)
        m.box("band", (2.9, 9.4, 2.9), (13.1, 11, 13.1), "trim", skip=("up", "down")); m.box("gem", (6.6, 8.8, 2.2), (9.4, 12.2, 3.2), "main"); m.box("gemset", (6.2, 8.4, 2.6), (9.8, 12.6, 3), "trim")
        for i, (z, h, w) in enumerate(((3.6, 3.2, 2.2), (5.8, 5.6, 2.8), (8.4, 7, 2.6), (11, 4.8, 2.2))):
            m.box(f"flame{i}", (8 - w / 2, 13, z), (8 + w / 2, 13 + h * .62, z + 2.4), "main", (-14, "x", (8, 13, z))); m.box(f"tip{i}", (7.4, 13 + h * .5, z + .5), (8.6, 13.6 + h, z + 1.9), "trim", (-22, "x", (8, 13, z)))
        m.mirror("horn1", (1.2, 10, 6), (3.2, 12, 8), "trim", (20, "z", (3.2, 11, 7))); m.mirror("horn2", (-0.2, 11.2, 5), (1.4, 14.6, 6.6), "trim", (-24, "x", (.6, 11.2, 5.8))); m.mirror("horn3", (0, 14, 2.8), (1.2, 17, 4), "main", (-34, "x", (.6, 14, 3.4)))
    elif name == "sapphire":  # fins and pearls
        shell(front=10.2, side=5.6, back=4.4)
        for i in range(5):
            m.box(f"pearl{i}", (3.9 + i * 1.75, 9.8 + .5 * (i == 2) * -1, 2.5), (5.1 + i * 1.75, 11, 3.4), "trim")
        m.box("fin1", (7.4, 13, 4.4), (8.6, 16.4, 8), "main", (-26, "x", (8, 13, 6))); m.box("fin2", (7.4, 12.6, 7), (8.6, 17.6, 10.6), "main", (-34, "x", (8, 13, 9))); m.box("fin3", (7.4, 9, 12.4), (8.6, 14, 15.4), "main", (-18, "x", (8, 10, 13)))
        for i, (y, l) in enumerate(((10.4, 5.6), (8.4, 4.8), (6.4, 3.8))):
            m.mirror(f"ear{i}", (2.7, y, 7), (3.3, y + 1.7, 7 + l + 2), "trim" if i % 2 else "main", (32, "y", (3, y, 7)))
        m.mirror("cheek", (3.1, 4.6, 3.3), (3.9, 9, 5.8), "stuff")
    elif name == "titanium":  # a closed helmet with a lit visor
        m.box("shell", (lo, 3.8, 3.6), (hi, 13, hi), "main", skip=("down",)); m.box("visor", (3.9, 7.4, 2.9), (12.1, 9.8, 3.6), "hot"); m.box("brow", (3.1, 9.8, 2.7), (12.9, 11.6, 4.2), "main")
        m.box("jaw", (5, 3.6, 2.7), (11, 7, 3.7), "grip"); m.box("vent1", (6, 5.6, 2.4), (10, 6.2, 2.8), "main"); m.box("vent2", (6, 4.4, 2.4), (10, 5, 2.8), "main")
        m.box("spine", (7.2, 13, 4.2), (8.8, 14, 13.4), "grip"); m.box("line", (7.7, 13.9, 5), (8.3, 14.3, 12.6), "hot"); m.mirror("disc", (2.5, 6.4, 7), (3.3, 10.4, 11), "grip"); m.mirror("light", (2.2, 7.8, 8.4), (2.6, 9, 9.6), "hot")
        m.box("mast", (12.8, 10.4, 9), (13.4, 17.4, 9.6), "grip"); m.box("bulb", (12.6, 17.2, 8.8), (13.6, 18.2, 9.8), "hot")
    elif name == "mythril":  # an elven circlet with leaves standing at the back
        m.box("band", (3.1, 9.8, 3.1), (12.9, 11.2, 12.9), "trim", skip=("up", "down")); m.box("cap", (3.5, 11, 6.6), (12.5, 12.8, 12.5), "stuff"); m.box("back", (3.5, 6, 11.8), (12.5, 11, 12.6), "stuff")
        m.box("gem", (7.2, 9.4, 2.3), (8.8, 12, 3.3), "main"); m.box("point", (7.5, 11.8, 2.6), (8.5, 14.2, 3.2), "trim")
        for i, (x, h, a) in enumerate(((7.1, 9.4, 0), (4.6, 7.4, 13), (2.6, 5, 26))):
            if i == 0:
                m.box("leaf0", (x, 11, 11.8), (x + 1.8, 11 + h, 12.5), "main", (14, "x", (8, 11, 12.2)))
            else:
                m.mirror(f"leaf{i}", (x, 10.6, 11.8 - i * .4), (x + 1.8, 10.6 + h, 12.5 - i * .4), "main", (a, "z", (x + .9, 10.6, 12)))
        m.mirror("ear", (2.5, 8.4, 6.6), (3.2, 12.6, 8.6), "trim", (-20, "x", (2.8, 9, 7.6))); m.mirror("drop", (2.6, 6, 7), (3.2, 8, 8), "main")
    elif name == "adamant":  # a horned skull
        shell(front=9.4, side=4.4, back=4)
        m.box("skull", (4.4, 9.2, 2.3), (11.6, 13.2, 3.6), "bone"); m.mirror("eye", (5.1, 9.8, 2), (6.9, 11.2, 2.5), "fire"); m.mirror("fang", (4.6, 7, 2.5), (5.8, 9.4, 3.5), "bone"); m.mirror("jaw", (3, 4.2, 3), (4.4, 8.4, 6), "bone")
        m.mirror("horn1", (0.2, 10.4, 5.8), (3.4, 13.2, 8.6), "bone", (16, "z", (3.4, 11.8, 7.2))); m.mirror("horn2", (-2, 11.4, 5.6), (0.4, 15.8, 8), "bone", (-10, "z", (-.8, 11.4, 6.8))); m.mirror("horn3", (-1.8, 15, 5), (0, 19, 6.8), "bone", (-26, "x", (-.9, 15, 6)))
        for i, z in enumerate((4.6, 7.2, 9.8)):
            m.box(f"spike{i}", (7.3, 12.8, z), (8.7, 15.4 + .8 * (i == 1), z + 1.4), "bone", (-16, "x", (8, 13, z)))
    else:  # astral: a halo of light over a circlet of stars
        m.box("band", (3.1, 9.6, 3.1), (12.9, 11.2, 12.9), "trim", skip=("up", "down")); m.box("cap", (3.5, 11, 3.5), (12.5, 12.8, 12.5), "sky"); m.box("back", (3.5, 5, 11.8), (12.5, 11, 12.6), "sky"); m.mirror("side", (3.4, 6, 7), (4.2, 11, 12), "sky")
        m.box("star1", (7.3, 8.6, 2.2), (8.7, 13.8, 3.2), "main"); m.box("star2", (5.6, 10.4, 2.3), (10.4, 11.8, 3.1), "main")
        y = 16.6
        for i, (a, b, d, e) in enumerate(((5.2, 1.4, 10.8, 2.6), (5.2, 13.4, 10.8, 14.6), (1.4, 5.2, 2.6, 10.8), (13.4, 5.2, 14.6, 10.8))):
            m.box(f"halo{i}", (a, y, b), (d, y + 1, e), "trim")
        for i, (x, z, a) in enumerate(((3.6, 3.6, 45), (12.4, 3.6, -45), (3.6, 12.4, -45), (12.4, 12.4, 45))):
            m.box(f"arc{i}", (x - 2.4, y, z - .6), (x + 2.4, y + 1, z + .6), "trim", (a, "y", (x, y, z)))
        for i, (x, yy, z) in enumerate(((0.6, 12.4, 8), (15.4, 13.6, 6.4), (8, 20, 8), (2.4, 19, 12.6))):
            m.box(f"mote{i}", (x - .7, yy - 1.1, z - .7), (x + .7, yy + 1.1, z + .7), "main", (45, "y", (x, yy, z)))
    m.layout()
    m.texture(skin(name))
    return m


def outlined(im, colour):
    a = np.asarray(im).copy()
    solid = a[..., 3] > 0
    p = np.pad(solid, 1); ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~solid
    a[ring] = [*colour, 255]
    return Image.fromarray(a, "RGBA")


def figure(name, parts, stand=0):
    """The worn suit as boxes: for the icons and for looking at it."""
    body, legs = worn(name)
    sheets = Image.new("RGBA", (256, 256)); sheets.paste(body, (0, 0)); sheets.paste(legs, (0, 64))
    m = Model(2, 256)

    def limb_(key, x0, y0, z0, w, h, d, u, v, page, swap=False, grow=0.5):
        m.box(key, (x0 - grow, y0 - grow, z0 - grow), (x0 + w + grow, y0 + h + grow, z0 + d + grow), "")
        o = page * 64
        side = {"west": (u, v + d, d, h), "north": (u + d, v + d, w, h), "east": (u + d + w, v + d, d, h), "south": (u + 2 * d + w, v + d, w, h), "up": (u + d, v, w, d), "down": (u + d + w, v, w, d)}
        if swap:
            side["west"], side["east"] = side["east"], side["west"]
        for f, (a, b, ww, hh) in side.items():
            m.at[(key, f)] = (a * 2, b * 2 + o, ww * 2, hh * 2, "")
    if "legs" in parts:
        limb_("waist", 4, 12, 6, 8, 12, 4, 16, 16, 1, grow=.3); limb_("lr", 4 - stand, 0, 6, 4, 12, 4, 0, 16, 1, grow=.3); limb_("ll", 8 + stand, 0, 6, 4, 12, 4, 0, 16, 1, True, .3)
    if "boots" in parts:
        limb_("br", 4 - stand, 0, 6, 4, 12, 4, 0, 16, 0); limb_("bl", 8 + stand, 0, 6, 4, 12, 4, 0, 16, 0, True)
    if "chest" in parts:
        limb_("body", 4, 12, 6, 8, 12, 4, 16, 16, 0); limb_("ar", 0, 12, 6, 4, 12, 4, 40, 16, 0); limb_("al", 12, 12, 6, 4, 12, 4, 40, 16, 0, True)
    m.image = sheets
    return m


def icon(name, part):
    dark = LOOK[name]["main"][0] if name not in ("titanium",) else LOOK[name]["grip"][0]
    if part == "helmet":
        s = {"amber": 1.35, "silver": 1.75, "adamant": 1.45, "astral": 1.5, "ruby": 1.6, "mythril": 1.7, "sapphire": 1.75, "titanium": 1.9}.get(name, 1.95)
        y = {"amber": 12.6, "silver": 9.6, "adamant": 11.4, "astral": 12.4, "ruby": 11.8, "mythril": 12.4, "sapphire": 10.4, "titanium": 10.4}.get(name, 9.6)
        im = helmet(name).render(32, s, 28, 14, (8, y, 8))
    elif part == "chestplate":
        im = figure(name, ("chest",)).render(32, 1.72, 18, 8, (8, 18, 8))
    elif part == "leggings":
        im = figure(name, ("legs",), .6).render(32, 2.05, 20, 8, (8, 8.6, 8))
    else:
        im = figure(name, ("boots",), 1.4).render(32, 2.3, 32, 14, (8, 3.4, 8))
    return outlined(im, dark)


if __name__ == "__main__":
    import sys
    names = list(LOOK)
    w, h = 134, 250
    sheet = Image.new("RGBA", (w * len(names), h + 4 * 100), (96, 100, 106, 255))
    for i, n in enumerate(names):
        fig = figure(n, ("legs", "boots", "chest"))
        base = fig.render((w, h), 5.6, 24, 8, (8, 17, 8))
        hel = helmet(n)
        for b in hel.boxes:  # the head stands on the shoulders
            b["m"] = moving(0, 20, 0) @ b["m"]
        top = hel.render((w, h), 5.6, 24, 8, (8, 17, 8))
        sheet.alpha_composite(base, (i * w, 0)); sheet.alpha_composite(top, (i * w, 0))
        for j, p in enumerate(("helmet", "chestplate", "leggings", "boots")):
            sheet.alpha_composite(icon(n, p).resize((96, 96), Image.NEAREST), (i * w + 16, h + j * 100))
    sheet.save(sys.argv[1])
