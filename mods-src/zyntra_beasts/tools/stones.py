"""Gems, ingots, raw lumps, ore in the rock and storage blocks: a pattern of its own for every ore."""
import numpy as np

from draw import Canvas, bevel, edge, poly, ramp, smooth
from gear import LOOK

FIRE = ramp("000000 c41c1c ff3b30 ff7a3a ffd08a")


ANT = ["..#..#..#...", "...#.#.#..#.", ".########.##", "##########.#", ".########.##", "...#.#.#..#.", "..#..#..#..."]


def ant(c, x0, y0, colour):
    """A fly in amber, or rather an ant."""
    for j, row in enumerate(ANT):
        for i, k in enumerate(row):
            if k == "#":
                c.dot(x0 + i, y0 + j, colour)


def facets(c, parts, ramp_):
    """Flat faces: [(tone, points), ...]"""
    for tone, pts in parts:
        c.paint(poly(c.x + .5, c.y + .5, pts), tone, ramp_)


def bar(c, r, dx=0, dy=0):
    """An ingot seen from above: its top, front and side."""
    p = lambda pts: [(x + dx, y + dy) for x, y in pts]
    facets(c, [(0.72, p([(3, 17), (20, 9), (29, 13), (12, 21)])), (0.42, p([(3, 17), (12, 21), (12, 27), (3, 23)])), (0.2, p([(12, 21), (29, 13), (29, 19), (12, 27)]))], r)
    c.paint(poly(c.x + .5, c.y + .5, p([(7, 17), (19.6, 11), (25, 13.4), (12.4, 19.2)])), 0.86, r)
    X, Y = c.x - dx, c.y - dy
    c.paint((np.abs((Y - 17) + 0.47 * (X - 3)) < 0.7) & (X > 3) & (X < 20) & (Y > 8), 0.99, r)


def material(name):
    c = Canvas(32)
    L, X, Y = LOOK[name], c.x + .5, c.y + .5
    M, T, G = L["main"], L["trim"], L["glow"][0]
    if name == "amber":
        r = np.hypot((X - 16) / 12.6, (Y - 17) / 10.4) + 0.05 * np.sin(np.arctan2(Y - 17, X - 16) * 3 + 1)
        c.paint(r < 1, 0.74 - 0.46 * smooth(X + 1.2 * Y, 22, 52) + 0.16 * (r < 0.62), M)
        c.paint(np.hypot((X - 10.5) / 4.6, (Y - 11.6) / 2.2) < 1, 0.97, M, outline=False)
        c.paint(np.hypot(X - 22, Y - 23) < 1.4, 0.75, M, outline=False)
        ant(c, 11, 14, L["grip"][0])
    elif name == "ruby":
        facets(c, [(0.66, [(8, 5), (24, 5), (30, 12), (2, 12)]), (0.85, [(8, 5), (13, 5), (10, 12), (2, 12)]), (0.99, [(13, 5), (19, 5), (22, 12), (10, 12)]), (0.52, [(19, 5), (24, 5), (30, 12), (22, 12)]),
                   (0.6, [(2, 12), (10, 12), (16, 28)]), (0.42, [(10, 12), (22, 12), (16, 28)]), (0.2, [(22, 12), (30, 12), (16, 28)])], M)
        c.paint(poly(X, Y, [(12.4, 13), (15.6, 13), (15.4, 22)]), 0.72, M, outline=False)
        c.dot(6, 9, G); c.dot(7, 8, M[-1]); c.dot(15, 7, M[-1]); c.dot(16, 7, M[-1])
    elif name == "sapphire":
        h = 11.4 * np.sqrt(np.clip(1 - ((Y - 19.5) / 9.4) ** 2, 0, 1)) * (Y > 19.5) + 11.4 * np.sin(np.clip((Y - 2) / 17.5, 0, 1) * np.pi / 2) ** 1.35 * (Y <= 19.5)
        d = np.abs(X - 16)
        c.paint((d < h) & (Y > 2), 0.7 - 0.5 * smooth(X + 0.7 * Y, 22, 44), M)
        for k in (0, 5.2, 10.4):
            c.paint((d < h - 1) & (np.abs(Y - 15.5 - k * 0.75 - 1.3 * np.sin(X * 0.75 + k)) < 0.7) & (Y > 11), 0.93 - 0.02 * k, M, outline=False)
        c.paint(np.hypot((X - 12.4) / 1.6, (Y - 11) / 3.6) < 1, 0.99, M, outline=False)
        c.dot(20, 25, G); c.dot(21, 24, G)
    elif name == "astral":
        a, b = np.abs(X - 16), np.abs(Y - 16)
        ring = np.abs(np.hypot((X - 16) * 0.8 + (Y - 16) * 0.35, (Y - 16) * 1.5 - (X - 16) * 0.5) - 11.6) < 0.9
        c.paint(ring & (Y < 17), 0.45, T)
        for p, q in ((14.6, 4.4), (4.4, 14.6)):
            m = a / p + b / q < 1
            c.paint(m, 0.5 + 0.3 * (X < 16) + 0.18 * (Y < 16) - 0.25 * ((X > 16) & (Y > 16)), M)
        c.paint(a + b < 4.6, 0.99, M)
        c.paint(ring & (Y >= 17), 0.75, T)
        for x, y in ((6, 6), (26, 5), (27, 26), (5, 25)):
            c.dot(x, y, G)
    else:
        bar(c, M)
        if name == "silver":  # a crescent moon stamped on it
            m = (np.hypot(X - 16, (Y - 15) * 1.8) < 4.6) & (np.hypot(X - 18.2, (Y - 14.4) * 1.8) > 4.0)
            c.paint(m, 0.5, T, outline=False)
        elif name == "cobalt":
            for k in (0, 6.4):
                c.paint((np.abs((X - 11.6 - k) + 0.9 * (Y - 17 + k * 0.47)) < 0.9) & (Y > 9) & (Y < 21) & (np.abs((Y - 15) + 0.47 * (X - 16)) < 3.4), 0.18, M, outline=False)
            for x, y in ((6, 18), (26, 13), (6, 21), (9, 23)):
                c.dot(x, y, G)
        elif name == "titanium":
            c.paint((np.abs((Y - 15.2) + 0.47 * (X - 16)) < 0.75) & (X > 9) & (X < 23), 0.55, T, outline=False)
            c.paint((np.abs((Y - 19.8) - 0.44 * (X - 3)) < 0.7) & (X > 3) & (X < 12), 0.5, T, outline=False)
            c.paint((np.abs((Y - 24.2) + 0.47 * (X - 12)) < 0.7) & (X >= 12) & (X < 29), 0.3, T, outline=False)
        elif name == "mythril":  # a leaf in relief
            p, q = ((X - 16) - 1.6 * (Y - 15)) / 2, ((X - 16) * 0.47 + (Y - 15))
            leaf = np.abs(q) < 2.3 * np.cos(np.clip(((X - 16)) / 7.6, -1, 1) * np.pi / 2)
            c.paint(leaf, 0.4, M, outline=False); c.paint(leaf & (np.abs(q) < 0.5), 0.99, M, outline=False)
            for x, y in ((25, 7), (28, 9), (6, 13)):
                c.dot(x, y, G)
        elif name == "adamant":
            crack = np.abs((Y - 15.4) + 0.47 * (X - 16) - 1.5 * np.sin(X * 0.95)) < 0.65
            c.paint(crack & (X > 6) & (X < 27), 0.7, FIRE, outline=False)
            c.paint((np.abs(X - 19 - 1.1 * np.sin(Y * 1.2)) < 0.6) & (Y > 18) & (Y < 23), 0.45, FIRE, outline=False)
            for pts in ([(20, 9), (23, 5.4), (24.2, 10.8)], [(9, 14.2), (10.4, 10), (13.4, 12.2)]):
                c.paint(poly(X, Y, pts), 0.6, T)
    return c.outline().image()


def raw(name):
    """A lump straight out of the rock."""
    c = Canvas(32)
    L, X, Y = LOOK[name], c.x + .5, c.y + .5
    M, G = L["main"], L["glow"][0]
    rock = ramp({"silver": "26282e 4b4f58 6c717c 8d93a0", "cobalt": "1b2030 353d55 505c7c 707fa6", "titanium": "17181b 34373d 50555d 6f757f", "mythril": "14211d 2c4239 456357 628879", "adamant": "120a0d 2b181f 452833 643c4b"}[name])
    ang, r = np.arctan2(Y - 17, X - 16), np.hypot(X - 16, (Y - 17) * 1.1)
    lump = r < 11.6 + 1.3 * np.sin(ang * 5 + 1) + 0.9 * np.sin(ang * 3)
    c.paint(lump, 0.75 - 0.6 * smooth(X + Y, 20, 46) + 0.15 * (np.sin(X * 0.9) * np.sin(Y * 1.1) > 0.35), rock)
    if name == "silver":  # wire silver: little trees of metal
        for x0, y0, s in ((10, 25, 1), (18, 26, -1), (23, 22, 1)):
            for i in range(15):
                x, y = x0 + i * 0.42 * s, y0 - i
                if i % 3 == 0:
                    for j in range(1, 4):
                        c.dot(x + j, y - j * 0.6, M[4]); c.dot(x - j, y - j * 0.6, M[3])
                c.dot(x, y, M[6]); c.dot(x + 1, y, M[3])
    elif name == "cobalt":  # round blue nodules
        for x, y, q in ((11, 13, 4.2), (19, 11, 3.8), (22, 18, 4.4), (14, 21, 4.6), (21, 25, 2.8), (8, 19, 2.6)):
            d = np.hypot(X - x, Y - y)
            c.paint(d < q, 0.62 - 0.36 * smooth((X - x) + (Y - y), -q, q) + 0.35 * (np.hypot(X - x + q * .35, Y - y + q * .35) < q * .32), M)
    elif name == "titanium":  # crossing blades
        for pts in ([(5, 22), (24, 6), (27, 9), (8, 25)], [(8, 8), (12, 6), (25, 22), (22, 25)], [(13, 26), (15, 12), (18, 12), (17, 27)]):
            m = poly(X, Y, pts); c.paint(m, bevel(m, 0.55, 0.35, 0.3), M)
        for x, y in ((17, 14), (16, 16), (21, 19)):
            c.dot(x, y, G)
    elif name == "mythril":  # a glowing vein that curls
        t = np.linspace(0, 4.6 * np.pi, 220)
        for a, b in zip(16 + (2 + t * .62) * np.cos(t), 17 + (2 + t * .56) * np.sin(t)):
            m = np.hypot(X - a, Y - b) < 1.35
            c.paint(m & lump, 0.45 + 0.35 * ((X - a) + (Y - b) < 0), M)
        for x, y in ((16, 17), (15, 16), (9, 9), (25, 12)):
            c.dot(x, y, G)
    else:  # adamant: burning cracks between plates
        for x, y, q in ((11, 12, 4.4), (20, 12, 4.2), (15, 20, 4.8), (23, 20, 3.6), (9, 20, 3)):
            m = np.maximum(np.abs(X - x), np.abs(Y - y)) + 0.4 * np.abs(X - x + Y - y) < q
            c.paint(m & lump, bevel(m, 0.45, 0.35, 0.25), M)
        c.paint(lump & (np.abs(Y - 16.4 - 1.6 * np.sin(X * 0.8)) < 0.8), 0.6, FIRE, outline=False)
        c.paint(lump & (np.abs(X - 15.6 - 1.2 * np.sin(Y * 0.9)) < 0.6) & (Y < 17), 0.45, FIRE, outline=False)
    return c.outline().image()


def ore(name, glow=0.0):
    """What is drawn over the rock, 32x32. glow 0..1 lights it up for the ores that shimmer."""
    c = Canvas(32)
    L, X, Y = LOOK[name], c.x + .5, c.y + .5
    M, G = L["main"], L["glow"][0]
    if name == "amber":
        for x, y, a, b in ((7, 7, 4.2, 3.2), (22, 5, 3, 2.4), (25, 14, 3.8, 4.4), (12, 18, 4.6, 3.6), (5, 26, 3, 2.6), (20, 26, 4.6, 3.2)):
            d = np.hypot((X - x) / a, (Y - y) / b)
            c.paint(d < 1, 0.66 - 0.4 * smooth((X - x) / a + (Y - y) / b, -1, 1) + 0.4 * (np.hypot(X - x + a * .35, Y - y + b * .35) < 1.1), M)
        for x, y in ((12, 19), (13, 19), (14, 18), (24, 15), (25, 16)):
            c.dot(x, y, L["grip"][0])
    elif name == "silver":
        for x0, y0, n, s in ((4, 13, 11, 1), (17, 14, 12, 1), (27, 27, 11, -1), (9, 30, 12, 1), (28, 10, 8, -1)):
            for i in range(n):
                x, y = x0 + i * 0.5 * s, y0 - i
                if i % 3 == 1:
                    for j in range(1, 4 - i // 6):
                        c.paint((np.hypot(X - x - j - .5, Y - y + j * .7 - .5) < .72) | (np.hypot(X - x + j - .5, Y - y + j * .7 - .5) < .72), 0.62, M)
                c.paint(np.hypot(X - x - .5, Y - y - .5) < .85, 0.86, M)
    elif name == "cobalt":
        for cx, cy in ((7, 8), (23, 7), (15, 18), (6, 26), (26, 24)):
            for x, y, q in ((-2.4, 0.6, 2.6), (2, -1, 3), (0.8, 2.8, 2.2)):
                d = np.hypot(X - cx - x, Y - cy - y)
                c.paint(d < q, 0.6 - 0.35 * smooth((X - cx - x) + (Y - cy - y), -q, q) + 0.36 * (np.hypot(X - cx - x + q * .4, Y - cy - y + q * .4) < 0.9), M)
    elif name == "ruby":
        for x, y, q, a in ((7, 8, 4.8, 0.2), (23, 6, 3.6, 0.6), (15, 17, 4.2, 0.0), (26, 19, 5, 0.35), (6, 25, 4, 0.5), (19, 28, 3, 0.1)):
            p = [(x + q * np.cos(a + k * np.pi / 3), y + q * np.sin(a + k * np.pi / 3)) for k in range(6)]
            for k in range(6):
                mid = a + (k + .5) * np.pi / 3
                c.paint(poly(X, Y, [(x, y), p[k], p[(k + 1) % 6]]), 0.45 + 0.34 * np.cos(mid - 3.9) + 0.18 * glow, M)
            c.paint(np.hypot(X - x, Y - y) < q * .42, 0.82 + 0.17 * glow, M, outline=False)
    elif name == "sapphire":
        for x, y, h, w, a in ((7, 9, 6.4, 2.8, 0.5), (22, 7, 5.6, 2.6, -0.6), (14, 20, 6.8, 3, -0.2), (26, 21, 6, 2.8, 0.4), (5, 26, 4.6, 2.2, -0.7)):
            u, v = (X - x) * np.sin(a) - (Y - y) * np.cos(a), (X - x) * np.cos(a) + (Y - y) * np.sin(a)
            m = np.abs(v) < w * np.clip((h - np.abs(u)) / (h * .45), 0, 1)
            c.paint(m, 0.5 - 0.22 * (v > w * .3) + 0.3 * (v < -w * .3) + 0.12 * (u > 0) + 0.12 * (np.floor(u) % 4 == 0), M)
    elif name == "titanium":
        for pts in ([(2, 10), (12, 3), (14, 5), (4, 13)], [(6, 4), (8, 3), (13, 12), (10, 13)], [(19, 3), (30, 9), (29, 12), (18, 6)], [(25, 2), (28, 3), (24, 13), (22, 12)], [(4, 20), (17, 18), (17, 21), (4, 24)], [(9, 15), (12, 15), (14, 26), (11, 27)],
                    [(19, 25), (30, 19), (31, 22), (20, 29)], [(23, 18), (26, 18), (28, 29), (25, 30)]):
            m = poly(X, Y, pts); c.paint(m, bevel(m, 0.5, 0.36, 0.3), M)
        for x, y in ((9, 7), (24, 7), (11, 20), (25, 24)):
            c.paint(np.hypot(X - x - .5, Y - y - .5) < 1.2, 0.7, L["trim"], outline=False)
    elif name == "mythril":
        for x0, y0, r0, s in ((9, 9, 5.4, 1), (24, 10, 4.4, -1), (13, 24, 5.2, -1), (27, 26, 4, 1)):
            t = np.linspace(0.2, 1, 90)
            for k in t:
                a = k * 3.3 * np.pi * s
                m = np.hypot(X - x0 - r0 * k * np.cos(a), Y - y0 - r0 * k * np.sin(a)) < 0.95
                c.paint(m, 0.5 + 0.3 * ((X - x0) + (Y - y0) < 0) + 0.2 * glow, M)
            c.paint(np.hypot((X - x0 - r0 * s) / 1.6, (Y - y0 - r0) / 3.0) < 1, 0.8 + 0.19 * glow, M)
    elif name == "adamant":
        for x, y, q in ((7, 7, 5), (23, 6, 4.2), (14, 17, 4.6), (27, 18, 4.4), (6, 26, 4.4), (20, 28, 4)):
            m = np.maximum(np.abs(X - x), np.abs(Y - y)) + 0.45 * np.abs((X - x) - (Y - y)) < q
            c.paint(m, bevel(m, 0.4, 0.38, 0.22), M)
            c.paint(m & (np.abs((Y - y) - 1.2 * np.sin((X - x) * 1.3)) < 0.75), 0.35 + 0.6 * glow, FIRE, outline=False)
    else:
        for x, y, q in ((7, 8, 5.6), (24, 6, 4.6), (16, 18, 6.4), (27, 24, 5), (6, 26, 4.4)):
            a, b = np.abs(X - x - .5), np.abs(Y - y - .5)
            for p, r in ((q, q * .3), (q * .3, q)):
                c.paint(a / p + b / r < 1, 0.55 + 0.3 * glow + 0.14 * ((X - x) + (Y - y) < 0), M)
            c.paint(a + b < q * .34, 0.99, M, outline=False)
        for x, y in ((14, 4), (18, 10), (3, 17), (24, 15), (12, 28), (20, 29), (30, 13)):
            c.dot(x, y, G if glow > 0.4 else M[4])
    return c.outline().image()


def block(name):
    """A storage block, 32x32."""
    c = Canvas(32)
    L, X, Y = LOOK[name], c.x + .5, c.y + .5
    M, T, G = L["main"], L["trim"], L["glow"][0]
    d = np.minimum(np.minimum(X, 32 - X), np.minimum(Y, 32 - Y))  # how far from the block's edge
    lit = (X + Y < 32)
    allm = np.ones(X.shape, bool)
    if name == "amber":
        c.paint(allm, 0.6 - 0.32 * smooth(X * .5 + Y, 6, 44) + 0.1 * np.sin(X * .42 + 1.4 * np.sin(Y * .3)), M, outline=False)
        c.paint(d < 1, 0.3 + 0.5 * lit, M, outline=False)
        for x, y, q in ((8, 9, 2.6), (24, 6, 1.6), (26, 22, 2.2), (5, 25, 1.5), (13, 27, 1.2)):  # bubbles
            r = np.hypot(X - x, Y - y); c.paint((r < q) & (r > q - 1), 0.9, M, outline=False); c.dot(x - q * .4, y - q * .4, M[-1])
        ant(c, 10, 13, L["grip"][0])
    elif name == "silver":
        c.paint(allm, 0.62 + 0.06 * (np.floor(X) % 4 == 0), M, outline=False)
        c.paint(d < 1, 0.35 + 0.6 * lit, M, outline=False); c.paint((d >= 2) & (d < 3), 0.35, M, outline=False); c.paint((d >= 3) & (d < 4), 0.95, M, outline=False)
        moon = (np.hypot(X - 15, Y - 16) < 8) & (np.hypot(X - 19, Y - 14.6) > 7)
        c.paint(moon, 0.45 + 0.3 * (X + Y < 27), T)
        for a, b in ((4.6, 1.5), (1.5, 4.6)):
            c.paint(np.abs(X - 21.5) / a + np.abs(Y - 13.5) / b < 1, 0.95, T, outline=False)
        for x, y in ((5, 5), (26, 5), (5, 26), (26, 26)):
            c.paint((np.abs(X - x - .5) + np.abs(Y - y - .5)) < 1.6, 0.55, T, outline=False)
        c.outline()
    elif name == "cobalt":
        px, py = X % 16, Y % 16
        e = np.minimum(np.minimum(px, 16 - px), np.minimum(py, 16 - py))
        c.paint(allm, 0.42 + 0.18 * (px + py < 14) + 0.05 * (np.floor(X + Y) % 3 == 0), M, outline=False)
        c.paint(e < 1, 0.1 + 0.6 * (px + py < 16), M, outline=False)
        r = np.hypot(np.abs(px - 8) - 5.5, np.abs(py - 8) - 5.5)
        c.paint(r < 1.3, 0.55 + 0.4 * ((px % 11) + (py % 11) < 5.4), T, outline=False)
        c.paint((np.abs(X - Y) < 2.2) & (np.abs(X - 16) < 12), 0.3 + 0.5 * (np.floor((X + Y) / 4) % 2), ramp("201800 4a3a08 ffd23e ffe88a"), outline=False)
    elif name == "ruby":
        px, py = X % 16 - 8, Y % 16 - 8
        t = np.where(np.abs(px) > np.abs(py), np.where(px < 0, 0.72, 0.28), np.where(py < 0, 0.95, 0.14))
        c.paint(allm, t, M, outline=False)
        c.paint(np.maximum(np.abs(px), np.abs(py)) < 3.6, 0.6 + 0.3 * (px + py < 0), M, outline=False)
        c.paint(np.maximum(np.abs(px), np.abs(py)) > 7, 0.35 + 0.45 * (px + py < 0), T, outline=False)
        for x, y in ((5, 5), (21, 5), (5, 21), (21, 21)):
            c.dot(x, y, M[-1]); c.dot(x + 1, y, M[-1])
    elif name == "sapphire":  # rows of waves
        c.paint(allm, 0.3, M, outline=False)
        for row in range(-1, 6):
            for k in range(-1, 4):
                x, y = k * 10.667 + (5.333 if row % 2 else 0), row * 6.4 + 6.4
                r = np.hypot(X - x, Y - y)
                m = (r < 6) & (Y <= y)
                c.paint(m, np.where(r > 5, 0.95, np.where(r > 3.9, 0.3, np.where(r > 2.9, 0.72, np.where(r > 1.9, 0.25, 0.6)))), M, outline=False)
    elif name == "titanium":
        c.paint(allm, 0.5 + 0.05 * (np.floor(X) % 3 == 0), M, outline=False)
        c.paint(d < 1, 0.25 + 0.65 * lit, M, outline=False)
        hexd = np.maximum(np.abs(X - 16) * 0.866 + np.abs(Y - 16) * 0.5, np.abs(Y - 16))
        c.paint((hexd < 11) & (hexd >= 10), 0.12, M, outline=False)
        c.paint(hexd < 10, 0.62 + 0.2 * (X + Y < 28) - 0.18 * (X + Y > 38), M, outline=False)
        c.paint((hexd < 7) & (hexd >= 5.8), 0.62, T, outline=False); c.paint(hexd < 3, 0.95, T, outline=False)
        for a, b in ((X, Y), (32 - X, Y), (X, 32 - Y), (32 - X, 32 - Y)):
            c.paint((np.abs(a - b) < 0.8) & (a > 2) & (a < 6.4), 0.55, T, outline=False)
    elif name == "mythril":  # a woven braid of leaves
        px, py = X % 16, Y % 8
        s = np.where(np.floor(Y / 8) % 2 == 0, 1, -1)
        q = (px - 8) * s
        leaf = np.abs(py - 4 - q * 0.18) < 3.7 * np.cos(np.clip(q / 8, -1, 1) * np.pi / 2) ** 0.7
        c.paint(allm, 0.12, M, outline=False)
        c.paint(leaf, 0.55 + 0.25 * (py < 4 + q * .18) + 0.02 * q, M, outline=False)
        c.paint(leaf & (np.abs(py - 4 - q * .18) < 0.6), 0.97, M, outline=False)
        c.paint(d < 1, 0.35 + 0.6 * lit, T, outline=False)
    elif name == "adamant":
        w = np.floor((X + 3.2 * np.sin(Y * .32)) / 10.7) + 3 * np.floor((Y + 2.6 * np.sin(X * .3)) / 10.7)
        c.paint(allm, 0.3 + 0.12 * (np.sin(w * 7.3) > 0) + 0.1 * (np.sin(X * 1.7) * np.sin(Y * 1.3) > .5), M, outline=False)
        pad = np.pad(w, 1, mode="edge"); crack = (pad[1:-1, 1:-1] != pad[1:-1, 2:]) | (pad[1:-1, 1:-1] != pad[2:, 1:-1])
        near = np.pad(crack, 1); near = near[:-2, 1:-1] | near[2:, 1:-1] | near[1:-1, :-2] | near[1:-1, 2:]
        c.paint(near & ~crack, 0.08, M, outline=False); c.paint(crack, 0.55 + 0.4 * (np.sin(X * .8 + Y * .5) > .2), FIRE, outline=False)
        c.paint(d < 1, 0.2 + 0.4 * lit, M, outline=False)
        for x, y in ((3, 3), (28, 3), (3, 28), (28, 28)):
            c.paint(np.maximum(np.abs(X - x - .5), np.abs(Y - y - .5)) < 1.6, 0.55 + 0.3 * (X + Y < x + y + 1), T, outline=False)
    else:  # a night sky with a constellation
        sky = ramp("0a0620 120a34 1c1150 2b1c78 4a2fae")
        c.paint(allm, 0.35 + 0.3 * np.sin(X * .21 + Y * .13) + 0.25 * np.sin(Y * .27 - X * .11), sky, outline=False)
        c.paint(d < 2, np.where(lit, 0.8, 0.45) - 0.2 * (d >= 1), M, outline=False)
        stars = [(7, 9), (13, 6), (18, 12), (25, 9), (22, 19), (14, 22), (8, 26)]
        for (x1, y1), (x2, y2) in zip(stars, stars[1:]):
            n = 24
            for k in range(n + 1):
                c.dot(x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n, L["trim"][2])
        for i, (x, y) in enumerate(stars):
            for a, b in ((3.4 - i % 2, 1), (1, 3.4 - i % 2)):
                c.paint(np.abs(X - x - .5) / a + np.abs(Y - y - .5) / b < 1, 0.97, M, outline=False)
        for x, y in ((4, 17), (27, 26), (19, 27), (11, 14), (28, 15), (20, 4), (24, 28), (5, 5)):
            c.dot(x, y, M[4 + (x + y) % 3])
    return c.image()


if __name__ == "__main__":
    import sys
    from PIL import Image
    s = 4
    names = list(LOOK)
    sheet = Image.new("RGBA", (len(names) * (32 * s + 6), 4 * (32 * s + 6)), (96, 100, 106, 255))
    rock = {"adamant": (97, 38, 38, 255), "astral": (221, 223, 165, 255)}
    for i, n in enumerate(names):
        o = Image.new("RGBA", (32, 32), rock.get(n, (125, 125, 125, 255))); o.alpha_composite(ore(n))
        for j, im in enumerate((material(n), raw(n) if n in ("silver", "cobalt", "titanium", "mythril", "adamant") else None, o, block(n))):
            if im:
                sheet.alpha_composite(im.resize((32 * s, 32 * s), Image.NEAREST), (i * (32 * s + 6), j * (32 * s + 6)))
    sheet.save(sys.argv[1])
