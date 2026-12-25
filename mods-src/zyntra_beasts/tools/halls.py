"""The five halls where the bosses sleep: built here block by block and written as the game's own structure templates.

Its lowest layer (y 0) lies in place of the topmost blocks of the land, and what the hall does not name stays as the land has it.
The game fits the land to the box of every piece, so a hall is cut into five, a middle and four sides: with one box there would be
square corners of earth round it. In the middle, on the floor at y 2, stands a marker with the tag zb.lair: foes.py puts the boss there."""
import gzip
import math
import struct

import numpy as np

ID = "zyntra_beasts"


# ------------------------------------------------------------------ the game's binary format
class F(float):
    """A float of four bytes; a plain Python float is written with eight."""


def tag(v):
    if isinstance(v, F):
        return 5, struct.pack(">f", v)
    if isinstance(v, bool):
        return 1, struct.pack(">b", v)
    if isinstance(v, (int, np.integer)):
        return 3, struct.pack(">i", int(v))
    if isinstance(v, float):
        return 6, struct.pack(">d", v)
    if isinstance(v, str):
        b = v.encode()
        return 8, struct.pack(">H", len(b)) + b
    if isinstance(v, dict):
        return 10, b"".join(bytes([t]) + struct.pack(">H", len(k)) + k.encode() + b for k, (t, b) in ((k, tag(x)) for k, x in v.items())) + b"\0"
    parts = [tag(x) for x in v]
    return 9, bytes([parts[0][0] if parts else 0]) + struct.pack(">i", len(parts)) + b"".join(b for _, b in parts)


# ------------------------------------------------------------------ building
class Hall:
    def __init__(s, r, h, seed):
        n = 2 * r + 1
        s.r, s.h = r, h
        s.a = np.full((n, h, n), -1, np.int32)  # -1: as the land has it
        s.names, s.ids, s.nbt, s.entities = [], {}, {}, []
        s.X, s.Y, s.Z = np.meshgrid(np.arange(-r, r + 1), np.arange(h), np.arange(-r, r + 1), indexing="ij")
        s.R, s.A = np.hypot(s.X, s.Z), np.degrees(np.arctan2(s.X, s.Z)) % 360  # angle 0 is the south, where one comes in
        s.rng = np.random.default_rng(seed)
        s.grain, s.soft, s.wide = s.rng.random(s.a.shape), s.noise(3.0), s.noise(7.0)
        s.P = np.stack([s.X, s.Y, s.Z], -1).astype(float)

    def noise(s, size):
        g = s.rng.random([int(d / size) + 3 for d in s.a.shape])
        for axis, d in enumerate(s.a.shape):
            t = np.arange(d) / size
            i, f = t.astype(int), t % 1
            f = f * f * (3 - 2 * f)
            f = f.reshape([-1 if k == axis else 1 for k in range(3)])
            g = np.take(g, i, axis) * (1 - f) + np.take(g, i + 1, axis) * f
        return g

    def id(s, name):
        if name not in s.ids:
            s.ids[name] = len(s.names)
            s.names.append(name)
        return s.ids[name]

    def put(s, where, what, grain=.4):
        """what: a block, or [(share, block), ...] in patches, as if laid by hand from several heaps."""
        if isinstance(what, str):
            s.a[where] = s.id(what)
            return
        at = np.nonzero(where)
        if not len(at[0]):
            return
        v = s.soft[at] * (1 - grain) + s.grain[at] * grain
        rank = np.empty(len(v))
        rank[np.argsort(v)] = np.arange(len(v)) / len(v)
        share = np.cumsum([w for w, _ in what]) / sum(w for w, _ in what)
        s.a[at] = np.array([s.id(b) for _, b in what])[np.searchsorted(share, rank, "right").clip(0, len(what) - 1)]

    def one(s, x, y, z, block, nbt=None):
        i, k = round(x) + s.r, round(z) + s.r
        if 0 <= i < s.a.shape[0] and 0 <= k < s.a.shape[2] and 0 <= y < s.h:
            s.a[i, round(y), k] = s.id(block)
            if nbt:
                s.nbt[i, round(y), k] = nbt

    def get(s, x, y, z):
        i, k = round(x) + s.r, round(z) + s.r
        inside = 0 <= i < s.a.shape[0] and 0 <= k < s.a.shape[2] and 0 <= y < s.h
        return s.names[s.a[i, y, k]] if inside and s.a[i, y, k] >= 0 else None

    def solid(s, x, y, z):
        b = s.get(x, y, z)
        return bool(b) and b != "air" and not any(w in b for w in ("lava", "water", "carpet", "chain", "lantern", "vine", "roots[", "moss[", "campfire", "candle", "hanging"))

    def box(s, x0, x1, y0, y1, z0, z1):
        return (s.X >= x0) & (s.X <= x1) & (s.Y >= y0) & (s.Y <= y1) & (s.Z >= z0) & (s.Z <= z1)

    def slab(s, y0, y1):
        return (s.Y >= y0) & (s.Y <= y1)

    def cone(s, base, tip, r, shaft=.5, sides=0, turn=0.0):
        """A crystal: straight for a part of its length, then to a point. Also gives how far along it a block lies."""
        b, t = np.array(base, float), np.array(tip, float)
        d = t - b
        length = np.linalg.norm(d)
        d /= length
        v = s.P - b
        along = v @ d / length
        off = v - (along * length)[..., None] * d
        u = np.cross(d, [0, 0, 1.0] if abs(d[2]) < .9 else [1.0, 0, 0])
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        p, q = off @ u, off @ w
        if sides:
            a = [turn + math.pi * k / (sides / 2) for k in range(sides)]
            dist = np.max([p * math.cos(k) + q * math.sin(k) for k in a], 0)
        else:
            dist = np.hypot(p, q)
        return (along >= 0) & (along <= 1) & (dist <= r * np.clip((1 - along) / (1 - shaft), 0, 1) + .15), along

    def tube(s, points, radii, steps=10):
        """A bent limb through the points. Gives where it is, how far along and how near its middle."""
        p, r = np.array(points, float), np.interp(np.linspace(0, len(points) - 1, (len(points) - 1) * steps + 1), range(len(points)), radii)
        ends = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        way = []
        for i in range(len(p) - 1):  # a smooth curve through all of them
            a, b, c, d = ends[i:i + 4]
            for t in np.arange(steps) / steps:
                way.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        way = np.array(way + [p[-1]])
        best, along = np.full(s.a.shape, 9e9), np.zeros(s.a.shape)
        for i, (c, k) in enumerate(zip(way, r)):
            lo = np.maximum(np.floor(c - k - 2).astype(int) + [s.r, 0, s.r], 0)
            hi = np.ceil(c + k + 2).astype(int) + [s.r + 1, 1, s.r + 1]
            if (hi <= 0).any():
                continue
            at = tuple(slice(a, b) for a, b in zip(lo, hi))
            d = np.linalg.norm(s.P[at] - c, axis=-1) / max(k, .3)
            better = d < best[at]
            best[at] = np.where(better, d, best[at]); along[at] = np.where(better, i / (len(way) - 1), along[at])
        return best <= 1.0, along, best

    def block(s, centre, axes, half):
        """A box turned any way."""
        v = s.P - np.array(centre, float)
        return np.all([np.abs(v @ (np.array(a, float) / np.linalg.norm(a))) <= h for a, h in zip(axes, half)], 0)

    def ball(s, centre, r, squash=1.0):
        v = s.P - np.array(centre, float)
        return np.sqrt(v[..., 0] ** 2 + (v[..., 1] / squash) ** 2 + v[..., 2] ** 2) <= r

    def chest(s, x, y, z, facing, loot):
        s.one(x, y, z, f"chest[facing={facing}]", {"id": "minecraft:chest", "LootTable": f"{ID}:chests/{loot}"})

    def hang(s, x, y, z, length, chain, end):
        """A chain down from y, and what hangs on it."""
        for k in range(length):
            if s.solid(x, y - k, z):
                return
            s.one(x, y - k, z, chain)
        s.one(x, y - length, z, end)

    def join(s):
        """Walls, fences and bars reach out to their neighbours, as they do when a player sets them."""
        for i, j, k in zip(*np.nonzero(s.a >= 0)):
            name = s.names[s.a[i, j, k]]
            if not name.endswith(("_wall", "_fence", "bars")):
                continue
            x, z = i - s.r, k - s.r
            on = {d: s.solid(x + dx, j, z + dz) for d, dx, dz in (("north", 0, -1), ("south", 0, 1), ("west", -1, 0), ("east", 1, 0))}
            if name.endswith("_wall"):
                above = s.solid(x, j + 1, z)
                straight = on["north"] == on["south"] and on["west"] == on["east"] and on["north"] != on["west"]
                sides = ",".join(f"{d}={('tall' if above else 'low') if v else 'none'}" for d, v in on.items())
                s.a[i, j, k] = s.id(f"{name}[{sides},up={str(not straight or bool(s.get(x, j + 1, z)) and s.get(x, j + 1, z) != 'air').lower()}]")
            else:
                s.a[i, j, k] = s.id(f"{name}[" + ",".join(f"{d}={str(v).lower()}" for d, v in on.items()) + "]")

    def lair(s, boss, yaw=0.0, y=2):
        s.entities.append({"pos": [s.r + .5, float(y), s.r + .5], "blockPos": [s.r, y, s.r], "nbt": {"id": "minecraft:marker", "Tags": ["zb.lair", f"zb.l_{boss}"], "Rotation": [F(yaw), F(0.0)]}})

    def pieces(s, name):
        """The five templates by name. The sides are fastened to the middle by jigsaw blocks, which turn into what they stand in for."""
        s.join()
        core, arm, r = 16, 14, s.r
        cuts = {"": (-core, core, -core, core), "_north": (-arm, arm, -r, -core - 1), "_south": (-arm, arm, core + 1, r), "_west": (-r, -core - 1, -arm, arm), "_east": (core + 1, r, -arm, arm)}
        for side, back, x, z in (("north", "south", 0, -1), ("south", "north", 0, 1), ("west", "east", -1, 0), ("east", "west", 1, 0)):
            for at, front, pool in ((core, side, f"{ID}:{name}_{side}"), (core + 1, back, "minecraft:empty")):
                was = s.get(x * at, 0, z * at)
                s.one(x * at, 0, z * at, f"jigsaw[orientation={front}_up]", {"id": "minecraft:jigsaw", "name": f"{ID}:hall_{front}", "target": f"{ID}:hall_{back if front == side else side}", "pool": pool, "joint": "aligned",
                                                                           "final_state": was if ":" in was else f"minecraft:{was}", "placement_priority": 0, "selection_priority": 0})
        return {f"{name}{k}": s.data(*cut) for k, cut in cuts.items()}

    def data(s, x0, x1, z0, z1):
        a = s.a[x0 + s.r:x1 + s.r + 1, :, z0 + s.r:z1 + s.r + 1]
        used = sorted(set(a[a >= 0].tolist()))
        new = {old: i for i, old in enumerate(used)}
        palette = []
        for old in used:
            name, _, props = s.names[old].partition("[")
            name = name if ":" in name else f"minecraft:{name}"
            palette.append({"id": name, **({"properties": dict(p.split("=") for p in props.rstrip("]").split(","))} if props else {})})
        order = np.argwhere(a >= 0)
        order = order[np.lexsort((order[:, 0], order[:, 2], order[:, 1]))]
        dx, dz = x0 + s.r, z0 + s.r
        blocks = [{"pos": [int(i), int(j), int(k)], "state": new[int(a[i, j, k])], **({"nbt": s.nbt[i + dx, j, k + dz]} if (i + dx, j, k + dz) in s.nbt else {})} for i, j, k in order.tolist()]
        own = [{**e, "pos": [e["pos"][0] - dx, e["pos"][1], e["pos"][2] - dz], "blockPos": [e["blockPos"][0] - dx, e["blockPos"][1], e["blockPos"][2] - dz]} for e in s.entities if x0 <= e["blockPos"][0] - s.r <= x1 and z0 <= e["blockPos"][2] - s.r <= z1]
        root = {"size": list(a.shape), "DataVersion": 5023, "palette": palette, "blocks": blocks, "entities": own}
        return gzip.compress(b"\x0a\0\0" + tag(root)[1], 9, mtime=0)


def polar(r, a):
    return r * math.sin(math.radians(a)), r * math.cos(math.radians(a))


def facing(x, z):
    """The side of the world that looks from here to the middle."""
    return ("west" if x > 0 else "east") if abs(x) > abs(z) else ("north" if z > 0 else "south")


# ------------------------------------------------------------------ 1. the Forgotten Forge
def forge():
    h = Hall(22, 27, 11)
    X, Y, Z, R, A = h.X, h.Y, h.Z, h.R, h.A
    rock = [(4, "deepslate_bricks"), (3, "deepslate_tiles"), (2, "cracked_deepslate_bricks"), (2, "cracked_deepslate_tiles"), (1.4, "cobbled_deepslate"), (.8, "tuff"), (.5, "mossy_cobblestone")]
    rough = [(3, "cobbled_deepslate"), (3, "deepslate"), (2, "tuff"), (1.6, "smooth_basalt"), (1, "andesite"), (.6, "mossy_cobblestone")]
    smooth = [(5, "polished_deepslate"), (1, "deepslate_tiles")]
    teal = [(3, "waxed_oxidized_cut_copper"), (1, "waxed_oxidized_copper")]
    edge = 20.2 + 1.6 * (h.wide[:, :1] - .5)
    h.put((R <= 19.6) & h.slab(2, 13), "air")
    h.put((R <= edge) & (Y == 0), rough)
    h.put((R <= edge - .6) & (Y == 1), rough); h.put((R <= 18.6) & (Y == 1), [(5, "deepslate_tiles"), (2, "cracked_deepslate_tiles"), (2, "polished_deepslate"), (1, "deepslate_bricks"), (.6, "cobbled_deepslate")])
    # the floor: rings, eight rays of verdigris and an anvil's hammer mark in the middle
    floor = Y == 1
    for r in (4.4, 9.4, 13.6):
        h.put(floor & (np.abs(R - r) < .55), smooth)
    ray = np.abs(((A + 22.5) % 45) - 22.5) * np.pi / 180 * R
    h.put(floor & (ray < .6) & (R > 5) & (R < 9), teal); h.put(floor & (np.abs(R - 11.4) < .5) & (np.abs(((A + 0) % 45) - 22.5) < 9), teal)
    h.put(floor & (R < 3.6), smooth); h.put(floor & (np.abs(X) <= 2) & (np.abs(Z + 1) <= 0), teal); h.put(floor & (X == 0) & (Z >= -1) & (Z <= 2), teal); h.put(floor & (np.abs(X) == 2) & (Z == -2), teal)
    for k in range(8):
        x, z = polar(9.4, k * 45); h.one(x, 1, z, "sea_lantern")
        x, z = polar(13.6, k * 45 + 22.5); h.one(x, 1, z, "sea_lantern")
    # a moat of lava with four bridges
    moat = floor & (R > 14.4) & (R < 16.6)
    h.put(moat, "lava"); h.put(moat & ((np.abs(X) < 2.6) & (Z > 0) | (np.abs(np.abs(X) - np.abs(Z)) < 3) & (Z < 0)), smooth)
    h.put(floor & (np.abs(X) < 1.6) & (Z < -11) & (Z > -17), "lava")
    h.put((Y == 2) & (np.abs(R - 14) < .5) & ~((np.abs(X) < 2.6) | (np.abs(np.abs(X) - np.abs(Z)) < 3) & (Z < 0)), "deepslate_tile_wall")
    # the giant's head in the back: a furnace whose mouth pours lava
    w = np.interp(np.arange(h.h), [2, 4, 7, 12, 15, 18, 20, 21], [6.4, 7.4, 8.4, 8.8, 8.4, 7.4, 5.8, 3])[None, :, None]
    front = -15.2 + 0 * X - .035 * X ** 2 + np.interp(np.abs(X), [0, 1, 2, 9], [.4, .3, 0, 0])
    front = front + np.where((Y >= 12) & (Y <= 13) & (np.abs(X) < 7.6), 2.2, 0) + np.where((np.abs(X) <= 1) & (Y >= 7) & (Y <= 11), np.interp(Y, [7, 8, 11], [3.4, 2.6, 1.2]), 0) + np.where((Y >= 6.5) & (Y <= 9) & (np.abs(X) > 4) & (np.abs(X) < 7.4), 1, 0)
    front = front + np.where((Y <= 3) & (np.abs(X) < 5.6), 1.4, 0) + np.where((Y == 6) & (np.abs(X) < 5), 1, 0) + 1.1 * (h.wide - .5) - np.where(Y > 15, (Y - 15) * .45, 0)
    head = (np.abs(X) <= w) & (Z <= front) & (Z >= -21.4 + .02 * X ** 2) & (Y >= 1) & (Y <= 21)
    h.put(head, [(4, "deepslate"), (3, "cobbled_deepslate"), (2.4, "deepslate_bricks"), (1.6, "tuff"), (1.2, "smooth_basalt"), (.5, "moss_block")])
    h.put(head & (Y >= 12) & (Y <= 13), [(3, "polished_deepslate"), (2, "deepslate_tiles")])
    eyes = (Y >= 10) & (Y <= 11) & (np.abs(X) >= 3) & (np.abs(X) <= 5) & ~((Y == 11) & (np.abs(X) == 3))
    h.put(head & eyes & (Z > -17), "air"); h.put(eyes & (Z == -17), "sea_lantern"); h.put(eyes & (Z == -16) & (np.abs(X) == 4) & (Y == 10), "zyntra_beasts:mythril_ore")
    mouth = (np.abs(X) <= 3.4) & (Y >= 3) & (Y <= 5) & ~((Y == 5) & (np.abs(X) > 2.5))
    h.put(mouth & (Z > -18) & (Z < -11), "air"); h.put(mouth & (Y == 3) & (Z > -18) & (Z <= -14), "lava"); h.put(mouth & (Y == 5) & (np.abs(X) == 2) & (Z == -14), "polished_deepslate"); h.put(mouth & (Z == -18), "magma_block")
    h.put((Y == 2) & (np.abs(X) <= 3) & (Z == -13), rock); h.put((np.abs(X) <= 1) & (Y == 3) & (Z == -13), "lava[level=1]"); h.put((np.abs(X) <= 1) & (Y >= 2) & (Y <= 3) & (Z == -12), "lava[level=8]"); h.put(floor & (np.abs(X) <= 1) & (Z == -12), "lava")
    # a brow band and temples of brass, and two chimneys that smoke
    h.put(head & (np.abs(X) > 7) & (Y >= 9) & (Y <= 11), teal)
    for sx in (-1, 1):
        r = np.hypot(X - sx * 5, Z + 18.6)
        h.put((r < 2.3) & h.slab(17, 24), [(3, "polished_basalt"), (2, "deepslate_bricks")]); h.put((r < 2.8) & ((Y == 20) | (Y == 25)), "polished_deepslate"); h.put((r < 1.4) & h.slab(19, 25), "air"); h.put((r < 1.4) & (Y == 23), "smooth_basalt")
        h.one(sx * 5, 24, -18.6, "campfire[lit=true,signal_fire=true,facing=south]")
    # behind the face, a small room with what the giant kept
    h.put(h.box(-3, 3, 2, 4, -21, -19), "air"); h.put(h.box(-3, 3, 1, 1, -21, -19), smooth); h.put(h.box(-4, 4, 2, 6, -22, -22) & ((np.abs(X) > 0) | (Y > 3)), rock); h.put(h.box(0, 0, 2, 3, -22, -21), "air")
    h.chest(-3, 2, -19, "east", "forge"); h.chest(3, 2, -19, "west", "forge"); h.one(-2, 2, -19, "zyntra_beasts:titanium_block"); h.one(2, 2, -19, "raw_iron_block"); h.one(0, 4, -20, "lantern[hanging=true]"); h.one(1, 2, -19, "anvil[facing=west]")
    # eight pillars, half of them broken; between the whole ones the ring of arches still stands
    heights = [13, 13, 8, 13, 13, 13, 6, 13]
    for k, top in enumerate(heights):
        a = 22.5 + 45 * k
        if 150 < a < 210:  # the head is there
            continue
        x, z = polar(18.6, a)
        u, v = (X - x) * math.cos(math.radians(a)) - (Z - z) * math.sin(math.radians(a)), (X - x) * math.sin(math.radians(a)) + (Z - z) * math.cos(math.radians(a))
        d = np.maximum(np.abs(u), np.abs(v))
        whole = top == 13
        up = top - (0 if whole else 1) * (h.soft * 4 - 1)
        h.put((d < 1.7) & (Y >= 1) & (Y <= up), rock); h.put((d < 2.6) & h.slab(1, 2), smooth)
        h.put((d < 1.7) & (Y == 5), teal)
        if whole:
            h.put((d < 2.6) & (Y == 12), smooth); h.put((d < 2.2) & (Y == 11), "deepslate_tiles")
    for k in range(8):
        if heights[k] == heights[(k + 1) % 8] == 13 and k not in (3, 7):
            a = 45 + 45 * k
            off = np.abs(((A - a + 180) % 360) - 180)
            if 130 < a < 230:
                continue
            h.put((np.abs(R - 18.6) < 1.5) & (off < 22.5) & (Y >= 13 + np.where(off < 14, 1, 0) - 0) & (Y <= 14 + np.where(off < 16, 1, 0)), rock)
            for da in (-9, 0, 9):
                x, z = polar(18.6, a + da)
                h.hang(round(x), 13, round(z), 2 + (da == 0) * 2, "iron_chain[axis=y]", "soul_lantern[hanging=true]")
    # the giant's hammer, driven into the ground, and his anvil
    axis = np.array([-.22, .93, .30]); axis /= np.linalg.norm(axis)
    side = np.cross(axis, [.3, 0, 1.0]); side /= np.linalg.norm(side)
    third = np.cross(axis, side)
    c = np.array([-15.5, 4.0, 11.5])
    m, t = h.cone(c, c + axis * 19, 1.35, .96)
    h.put(m, [(3, "stripped_warped_hyphae"), (1, "warped_hyphae")]); h.put(m & ((np.abs(t - .55) < .04) | (np.abs(t - .7) < .04) | (np.abs(t - .85) < .04) | (t > .95)), "waxed_cut_copper")
    h.put(h.block(c, (side, axis, third), (5.2, 2.3, 2.3)), [(3, "polished_deepslate"), (2, "deepslate_tiles"), (1, "smooth_basalt")]); v = h.P - c
    h.put(h.block(c, (side, axis, third), (5.4, 2.7, 2.7)) & (np.abs(np.abs(v @ side) - 3.7) < .8), teal); h.put(h.block(c, (side, axis, third), (1.2, 2.5, 2.5)) & (np.abs(v @ third) > 1.6), "waxed_oxidized_copper_bulb[lit=true,powered=false]")
    a = math.radians(45); u, w2 = (math.cos(a), 0, -math.sin(a)), (math.sin(a), 0, math.cos(a)); c = np.array([12.8, 0, 13.2])
    for y, long, wide, mat in ((2, 3.6, 2.4, "polished_deepslate"), (3, 2.6, 1.7, "polished_deepslate"), (4, 1.9, 1.2, "deepslate_tiles"), (5, 2.6, 1.6, "polished_deepslate"), (6, 4.6, 2.2, "smooth_basalt"), (7, 4.6, 2.2, "smooth_basalt")):
        h.put(h.block(c + [0, y, 0], (u, (0, 1, 0), w2), (long, .5, wide)), [(3, mat), (1, "polished_deepslate" if y > 5 else "deepslate_bricks")])
    m, _ = h.cone(c + [u[0] * 4, 6.5, u[2] * 4], c + [u[0] * 8.2, 7.4, u[2] * 8.2], 1.8, .1); h.put(m, "smooth_basalt")
    h.put(h.block(c + [0, 6.5, 0], (u, (0, 1, 0), w2), (4.8, 1.0, 2.6)) & (np.abs(np.abs((h.P - c) @ np.array(u)) - 3.6) < .6), "waxed_cut_copper")
    h.chest(17, 2, 8, "west", "forge")
    # tools about the place, braziers at the way in
    for x, z, b in ((-17, -4, "blast_furnace[facing=east,lit=true]"), (-17, -5, "blast_furnace[facing=east,lit=true]"), (-17, -3, "anvil[facing=north]"), (17, -4, "smithing_table"), (17, -5, "grindstone[face=floor,facing=west]"), (17, -3, "lava_cauldron"), (17, -2, "barrel[facing=up]"), (-17, 3, "barrel[facing=up]"), (-17, 4, "barrel[facing=east]"), (17, 0, "raw_copper_block"), (-16, 5, "raw_iron_block")):
        h.one(x, 2, z, b)
    h.one(-17, 3, 4, "lantern"); h.one(17, 3, -4, "lantern")
    for sx in (-1, 1):
        h.put(h.box(sx * 4 - 1, sx * 4 + 1, 1, 2, 17, 19), smooth); h.put(h.box(sx * 4, sx * 4, 3, 4, 18, 18), "deepslate_tile_wall"); h.one(sx * 4, 5, 18, "soul_campfire[lit=true,facing=south]")
    h.put((Y == 1) & (np.abs(X) <= 2) & (Z >= 18) & (Z <= 19), smooth); h.put((Y == 1) & (np.abs(X) <= 2) & (Z == 20), "deepslate_tile_stairs[facing=north,half=bottom]"); h.put((Y == 1) & (np.abs(X) <= 2) & (Z > 20), "air")
    h.put((Y == 2) & (R > 13) & (R < 19) & (h.a == h.ids["air"]) & (h.grain > .965), "cobbled_deepslate_slab[type=bottom]"); h.put((Y == 2) & (R > 17) & (h.a == h.ids["air"]) & (h.grain < .05), "cobbled_deepslate_wall")
    h.lair("gromm")
    return h


# ------------------------------------------------------------------ 2. the Ashen Citadel
def citadel():
    h = Hall(22, 34, 23)
    X, Y, Z, R, A = h.X, h.Y, h.Z, h.R, h.A
    wall = [(4, "polished_blackstone_bricks"), (2, "cracked_polished_blackstone_bricks"), (2, "blackstone"), (1.2, "basalt"), (.35, "gilded_blackstone"), (.8, "red_nether_bricks")]
    dark = [(3, "blackstone"), (2, "smooth_basalt"), (2, "basalt"), (1, "polished_blackstone")]
    red = [(3, "red_nether_bricks"), (1, "chiseled_nether_bricks"), (1, "cracked_nether_bricks")]
    D = np.max([X * math.sin(math.radians(a)) + Z * math.cos(math.radians(a)) for a in range(0, 360, 45)], 0)  # an octagon
    floor = Y == 1
    h.put((D <= 18.6) & h.slab(2, 14), "air")
    h.put((D <= 19.6 + (h.wide[:, :1] - .5) * 1.4) & (Y == 0), dark); h.put((D <= 19.2) & floor, dark)
    h.put((D <= 17.4) & floor, [(4, "polished_blackstone"), (3, "polished_blackstone_bricks"), (2, "blackstone"), (1, "cracked_polished_blackstone_bricks"), (.6, "basalt")])
    # a wheel of flame on the floor: eight bent tongues
    turn = ((A + R * 5.5) % 45) / 45
    h.put(floor & (R > 3) & (R < 11.2) & (turn < .34 - .018 * R), red); h.put(floor & (R > 3.4) & (R < 9.6) & (np.abs(turn - .1) < .035), "shroomlight")
    h.put(floor & (np.abs(R - 11.8) < .55), red); h.put(floor & (R < 2.6), red); h.put(floor & (R < 1.2), "shroomlight"); h.put(floor & (np.abs(R - 2.6) < .4), "polished_blackstone")
    moat = floor & (D > 13) & (D < 15.6)
    h.put(moat, "lava")
    for ax, off in (("x", 0), ("z", 0)):
        across = np.abs(X if ax == "x" else Z)
        h.put(moat & (across < 1.6), "polished_blackstone_bricks"); h.put((Y == 2) & (D > 12.6) & (D < 16) & (np.abs(across - 2) < .5) & ((Z if ax == "x" else np.abs(X)) > 0), "polished_blackstone_brick_wall")
    h.put((Y == 2) & (D > 12.1) & (D <= 13) & (np.abs(X) > 1.6) & (np.abs(Z) > 1.6) & ~((Z < -9) & (np.abs(X) < 7)), "polished_blackstone_brick_wall")
    # the wall round it, bitten by time
    top = 7.5 + 2.6 * (h.wide[:, :1] - .35) - 5 * (h.wide[:, 4:5] > .74)
    ring = (D > 17.4) & (D <= 19.4)
    h.put(ring & (Y >= 1) & (Y <= top), wall); h.put(ring & (Y == 6) & (Y <= top), red)
    along = (A * 19 * np.pi / 180).astype(int)
    h.put((D > 18.4) & (D <= 19.4) & (Y > top) & (Y <= top + 1.6) & (along % 3 != 0) & (top > 6), "polished_blackstone_bricks")
    slit = ring & h.slab(3, 5) & (np.abs(((A + 22.5) % 45) - 22.5) > 6) & (np.abs(((A + 22.5) % 45) - 22.5) < 8.4)
    h.put(slit, "orange_stained_glass"); h.put(slit & (D < 18.4) & (Y == 4), "shroomlight")
    # the gate
    gate = (np.abs(X) <= 2) & (Z > 16) & (Y >= 2) & (Y <= 6) & ~((np.abs(X) == 2) & (Y == 6))
    h.put((np.abs(X) <= 4) & (Z > 16.4) & (Z < 20.6) & h.slab(1, 9), wall); h.put((np.abs(X) <= 3) & (Z > 17.4) & (Z < 21) & (Y >= 7) & (Y <= 8), red); h.put(gate & (Z < 21), "air"); h.put((np.abs(X) <= 2) & (Z == 19) & (Y >= 5) & (Y <= 6), "iron_bars")
    h.put((Y == 1) & (np.abs(X) <= 2) & (Z > 16) & (Z < 20.6), "polished_blackstone_bricks"); h.put((Y == 1) & (np.abs(X) <= 2) & (Z == 21), "polished_blackstone_brick_stairs[facing=north,half=bottom]")
    # towers at the corners like claws, a fire on every other one
    heights = [21, 16, 13, 24, 24, 13, 16, 21]
    for k, top in enumerate(heights):
        a = 22.5 + 45 * k
        x, z = polar(20.0, a)
        r = np.maximum(np.maximum(np.abs(X - x), np.abs(Z - z)), (np.abs(X - x) + np.abs(Z - z)) * .72)
        w = np.interp(np.arange(h.h), [0, 3, 8, top], [3.1, 2.4, 2.0, 1.4])[None, :, None]
        h.put((r <= w) & (Y >= 0) & (Y <= top - 5), wall); h.put((r <= w + .5) & (Y == top - 5), "polished_blackstone"); h.put((r <= w + .3) & (Y == 8), red)
        if k in (0, 7, 2, 5):
            h.put((r <= 1.9) & (Y == top - 4), "polished_blackstone_bricks"); h.put((r <= .9) & (Y == top - 4), "magma_block"); h.one(x, top - 3, z, "campfire[lit=true,signal_fire=true,facing=south]")
        ox, oz = x / 20, z / 20
        for da in (-1, 1) if k in (0, 7, 2, 5) else (0,):
            sx, sz = ox * math.cos(da * 1.1) - oz * math.sin(da * 1.1), ox * math.sin(da * 1.1) + oz * math.cos(da * 1.1)
            m, t, _ = h.tube([(x + sx * .6, top - 6, z + sz * .6), (x + sx * 1.9, top - 2.5, z + sz * 1.9), (x + sx * 1.7, top + 1, z + sz * 1.7), (x - sx * .4, top + 4.5, z - sz * .4)], [1.2, 1.1, .8, .35])
            h.put(m, [(3, "smooth_basalt"), (1, "blackstone")]); h.put(m & (t > .8), "crying_obsidian")
    # the throne: steps, a seat, a tall back, and two horns that hold the sun of ash
    for y, x1, z0 in ((1, 6, -12), (2, 5, -13), (3, 4, -14), (4, 3, -15)):
        h.put((Y == y) & (np.abs(X) <= x1) & (Z <= z0) & (Z >= -18), [(3, "polished_blackstone_bricks"), (1, "polished_blackstone")]); h.put((Y == y) & (np.abs(X) <= 1) & (Z <= z0) & (Z >= -18), red); h.put((Y == y) & (np.abs(X) <= x1 - 1) & (Z == z0), "polished_blackstone_brick_stairs[facing=north,half=bottom]")
    back = np.interp(np.arange(h.h), [5, 11, 14, 16], [2.6, 2.3, 1.4, .2])[None, :, None]
    h.put((np.abs(X) <= back) & (Z <= -17) & (Z >= -18) & (Y >= 5) & (Y <= 16), wall); h.put((np.abs(X) <= 1) & (Z == -17) & (Y >= 6) & (Y <= 11), red); h.put((X == 0) & (Z == -17) & ((Y == 9) | (Y == 12)), "shroomlight")
    h.put((np.abs(X) <= 1) & (Y == 5) & (Z == -16), "red_nether_brick_slab[type=bottom]"); h.put((np.abs(X) == 2) & (Y == 5) & (Z >= -17) & (Z <= -15), "polished_blackstone"); h.put((np.abs(X) == 2) & (Y == 6) & (Z == -15), "candle[candles=3,lit=true]")
    for s in (-1, 1):
        m, t, mid = h.tube([(s * 4.4, 0, -18), (s * 7.6, 8, -19.4), (s * 11.4, 16, -19), (s * 11, 24, -16.4), (s * 6.6, 30.6, -13)], [2.7, 2.5, 2.1, 1.5, .5], 14)
        band = (t * 17 % 1) < .28
        h.put(m, [(4, "blackstone"), (2, "smooth_basalt"), (1, "basalt")]); h.put(m & band, "polished_basalt"); h.put(m & (h.soft > .66) & (mid > .6) & ~band, "magma_block"); h.put(m & (t > .86), "crying_obsidian")
    c = (0, 25, -14.6)
    h.put(h.ball(c, 3.6), [(3, "orange_stained_glass"), (2, "yellow_stained_glass"), (1, "red_stained_glass")]); h.put(h.ball(c, 2.6), "shroomlight")
    v = h.P - np.array(c); n = np.array([.25, .9, .35]); n /= np.linalg.norm(n)
    h.put((np.abs(v @ n) < .55) & (np.abs(np.linalg.norm(v, axis=-1) - 5.4) < .6) & (h.a < 0), [(2, "smooth_basalt"), (1, "magma_block")])
    # what lies about: chests by the throne, cinders, braziers
    h.chest(-5, 3, -17, "south", "citadel"); h.chest(5, 3, -17, "south", "citadel"); h.chest(-16, 2, 4, "east", "citadel")
    for k in range(8):
        x, z = polar(12.0, k * 45 + 22.5)
        h.one(x, 2, z, "polished_blackstone_wall"); h.one(x, 3, z, "chiseled_polished_blackstone"); h.one(x, 4, z, "campfire[lit=true,signal_fire=false,facing=south]")
    empty = h.a == h.ids["air"]
    h.put((Y == 2) & empty & (D > 15.8) & (D < 17) & (h.grain > .93), "gilded_blackstone"); h.put((Y == 2) & empty & (D > 15.8) & (D < 17) & (h.grain < .1), "blackstone_slab[type=bottom]")
    for k in range(18):  # thorns of basalt outside
        a = 20 * k + 7 * (h.grain[k, 0, 3] - .5) * 2
        if a < 16 or a > 344 or 160 < a < 200:
            continue
        x, z = polar(20.8, a); ex, ez = polar(23.4, a)
        m, t = h.cone((x, 0, z), (ex, 4 + 4 * h.grain[k, 1, 5], ez), 1.2, .1)
        h.put(m & (h.a < 0), [(2, "basalt"), (1, "smooth_basalt")])
    h.lair("ignar")
    return h


# ------------------------------------------------------------------ 3. the Ice Spire
def spire():
    h = Hall(22, 44, 37)
    X, Y, Z, R, A = h.X, h.Y, h.Z, h.R, h.A
    pale = [(3, "snow_block"), (3, "packed_ice"), (2, "calcite"), (1.4, "polished_diorite"), (1, "smooth_quartz")]
    ice = [(4, "packed_ice"), (3, "blue_ice"), (2, "light_blue_stained_glass"), (.6, "white_stained_glass")]
    floor = Y == 1
    h.put((R <= 18.6) & h.slab(2, 13), "air")
    h.put((R <= 20 + (h.wide[:, :1] - .5) * 2) & (Y == 0), [(2, "packed_ice"), (2, "snow_block"), (1, "calcite")]); h.put((R <= 18.8) & floor, pale)
    # the floor is a snowflake of six arms
    h.put((R <= 15.4) & floor, [(5, "snow_block"), (2, "smooth_quartz")])
    for k in range(6):
        a = math.radians(60 * k)
        u, v = X * math.sin(a) + Z * math.cos(a), X * math.cos(a) - Z * math.sin(a)
        arm = (u > 0) & (np.abs(v) < .75) & (u < 14.4)
        for at, long in ((4.5, 3), (8.2, 4.6), (12, 2.8)):
            arm |= (np.abs((u - at) - np.abs(v) * .72) < .72) & (np.abs(v) < long) & (u > 0)
        h.put(floor & arm, "packed_ice")  # snow never lies on it: the pattern stays clear
        for at in (4.5, 8.2, 12):
            h.one(math.sin(a) * at, 1, math.cos(a) * at, "sea_lantern")
    h.put(floor & (R < 2.4), "packed_ice"); h.one(0, 1, 0, "sea_lantern"); h.put(floor & (np.abs(R - 15.6) < .6), "packed_ice")
    # a low wall of quartz with lanterns
    rim = (R > 16.6) & (R <= 18.6) & ~((np.abs(X) < 4) & (Z > 0))
    h.put(rim & (Y <= 2) & (Y > 0), [(2, "quartz_bricks"), (2, "packed_ice"), (1, "snow_block")]); h.put(rim & (Y == 3) & (R > 17.4) & (h.soft > .36), "diorite_wall")
    for k in range(12):
        x, z = polar(16.4, 15 + 30 * k)
        h.put((np.maximum(np.abs(X - x), np.abs(Z - z)) < .9) & h.slab(2, 4), "quartz_pillar[axis=y]"); h.one(x, 5, z, "chiseled_quartz_block"); h.one(x, 6, z, "soul_lantern[hanging=false]")

    def shard(base, tip, r, sides=6, shaft=.45, lit=True):
        m, t = h.cone(base, tip, r, shaft, sides, .4)
        h.put(m, ice, .15)
        h.put(m & (t < .16), [(2, "snow_block"), (2, "packed_ice"), (1, "calcite")]); h.put(m & (t > .86), [(1, "white_stained_glass"), (2, "light_blue_stained_glass")])
        if lit and r > 1.9:
            inner, t = h.cone(base, tip, r * .3, shaft, 0)
            h.put(inner & (t > .12) & (t < .84) & ((t * 100).astype(int) % 24 < 9), "sea_lantern")

    # crystals burst out all round
    sizes = [17, 10, 21, 13, 9, 18, 0, 0, 0, 18, 9, 13, 21, 10, 17]
    for i, long in enumerate(sizes):
        a = 24 + i * 312 / (len(sizes) - 1)
        if not long:
            continue
        x, z = polar(19.2, a); lean = .5 + .25 * h.grain[i, 0, 0]
        ex, ez = polar(19.2 + long * lean * .36, a + (h.grain[i, 1, 0] - .5) * 18)
        shard((x, -1, z), (ex, long, ez), 1.25 + long * .05)
        for d in (-1, 1):
            bx, bz = polar(18.8 + h.grain[i, 2, d], a + d * 6.4); tx, tz = polar(20.4 + long * .14, a + d * (9 + 6 * h.grain[i, 3, d]))
            shard((bx, -1, bz), (tx, long * (.42 + .22 * h.grain[i, 4, d]), tz), 1.25)
    # the throne, and behind it a fan of blades with the spire in the middle
    for y, x1, z0 in ((2, 5, -10), (3, 4, -11), (4, 3, -12)):
        h.put((Y == y) & (np.hypot(X, (Z + 15) * 1.05) <= x1 + 1.6) & (Z <= z0), [(2, "smooth_quartz"), (1, "quartz_bricks"), (1, "snow_block")]); h.put((Y == y) & (np.abs(X) <= 1) & (Z == z0), "quartz_stairs[facing=north,half=bottom]")
    long = [15, 20, 27, 41, 27, 20, 15]
    for i, n in enumerate(long):
        s = i - 3
        a = math.radians(s * 17)
        if s:
            shard((s * 1.7, 1, -16.6), (s * 1.7 + math.sin(a) * n, 1 + math.cos(a) * n, -18.4 - .4 * abs(s)), 1.7 + .035 * n)
    shard((0, 1, -16.4), (0, 42, -17), 3.6, 8, .3)
    h.put((np.abs(X) <= 1) & (Z >= -14) & (Z <= -13) & (Y == 5), "smooth_quartz"); h.put((np.abs(X) == 2) & (Z >= -14) & (Z <= -13) & h.slab(5, 6), "blue_ice"); h.put((np.abs(X) <= 1) & (Z == -14) & h.slab(6, 9), [(1, "light_blue_stained_glass"), (1, "packed_ice")]); h.put((np.abs(X) <= 1) & (Z == -13) & (Y == 6), "light_blue_carpet")
    # splinters that hang in the air round the spire
    for k in range(9):
        a, y = k * 131, 17 + k * 2.3
        x, z = 7.4 * math.sin(math.radians(a)), -15.5 + min(5.4, 5.8) * math.cos(math.radians(a))
        n = 1.6 + 1.4 * h.grain[k, 6, 6]
        for d in (-1, 1):
            m, t = h.cone((x, y, z), (x + .5, y + d * n * (1.7 if d < 0 else 1), z), 1.1, 0, 4)
            h.put(m & (h.a < 0), [(2, "light_blue_stained_glass"), (1, "blue_ice")])
        h.one(x, round(y), z, "sea_lantern")
    # the way in: two blades crossed over it
    for s in (-1, 1):
        shard((s * 6.4, 0, 18.6), (-s * 4.6, 17.5, 18.2), 1.9, 6, .5)
    h.put((np.abs(X) <= 2) & (Z >= 15) & (Z <= 21) & h.slab(2, 6), "air"); h.put(floor & (np.abs(X) <= 2) & (Z >= 15) & (Z <= 19), "smooth_quartz"); h.put(floor & (np.abs(X) <= 2) & (Z == 20), "quartz_stairs[facing=north,half=bottom]"); h.put(floor & (np.abs(X) <= 2) & (Z == 21), "air")
    h.chest(-4, 3, -14, "south", "spire"); h.chest(4, 3, -14, "south", "spire"); h.chest(15, 2, 3, "west", "spire")
    h.put((Y == 2) & (h.a == h.ids["air"]) & (R > 12.5) & (R < 16.4) & (h.soft > .7), "snow[layers=2]"); h.put((Y == 2) & (h.a == h.ids["air"]) & (R > 13.6) & (R < 16.4) & (h.grain > .95), "light_blue_candle[candles=2,lit=true]")
    h.lair("krista")
    return h


# ------------------------------------------------------------------ 4. the Sanctuary of Roots
def sanctuary():
    h = Hall(22, 46, 41)
    X, Y, Z, R, A = h.X, h.Y, h.Z, h.R, h.A
    bark = [(6, "dark_oak_wood"), (2.4, "muddy_mangrove_roots"), (1.2, "stripped_dark_oak_wood"), (1, "moss_block"), (.8, "spruce_wood")]
    floor = Y == 1
    h.put((R <= 18) & h.slab(2, 12), "air")
    h.put((R <= 19.4 + (h.wide[:, :1] - .5) * 3) & (Y == 0), [(3, "packed_mud"), (2, "mud_bricks"), (1, "mossy_cobblestone")])
    h.put((R <= 18.6 + (h.wide[:, :1] - .5) * 2) & floor, [(4, "packed_mud"), (3, "mud_bricks"), (2, "mossy_cobblestone"), (2, "mossy_stone_bricks"), (1, "cracked_stone_bricks")])
    # a spiral of old stones on the floor, with sick lights in it
    turn = ((A + R * 15) % 120) / 120
    h.put(floor & (R > 2.6) & (R < 13.5) & (turn < 1.7 / np.maximum(R, 2)), [(3, "mossy_stone_bricks"), (1, "chiseled_stone_bricks"), (1, "chiseled_tuff_bricks")])
    for k in range(12):
        x, z = polar(3.4 + k * .86, k * 71 + 20)
        h.one(x, 1, z, "verdant_froglight[axis=y]")
    h.put(floor & (R < 2.3), "chiseled_tuff"); h.one(0, 1, 0, "verdant_froglight[axis=y]")
    pool = floor & (h.wide > .66) & (R > 8) & (R < 16)
    h.put(pool, "water"); h.put((Y == 2) & pool[:, 1:2].repeat(h.h, 1) & (h.grain > .8), "lily_pad")
    # eight roots rise, arch over the floor and twist into a trunk
    ends, tips = [], []
    for k in range(8):
        a, j = 22.5 + 45 * k, h.grain[k, 0, 7] - .5
        at = lambda r, da, y: (*polar(r, a + da + j * 8), y)
        way = [at(21.5, -9, -1), at(19.6, -4, 3), at(17.8, 3, 8), at(13.4, 14, 13.6 + j * 2), at(7.6, 32, 17.4), at(4.0, 60, 21), at(2.6, 110, 27), at(2.2, 160, 33)]
        m, t, mid = h.tube([(x, y, z) for x, z, y in way], [2.5, 2.1, 1.9, 1.9, 2.1, 2.3, 2.2, 1.6], 10)
        h.put(m & (Y >= 0), bark, .55); h.put(m & (mid > .74) & (h.soft > .72) & (t < .62), "moss_block")
        h.put(m & (mid > .7) & (h.grain > .985) & (t > .2), "verdant_froglight[axis=y]")
        ends.append((m, a))
        for da, r2, w in ((-20, 23, 1.2), (13, 23.4, 1.1), (-4, 24.5, 1.3)):  # its toes in the ground
            (x0, z0), (x1, z1), (x2, z2) = polar(19.6, a - 4), polar(21, a + da * .7), polar(r2, a + da)
            m2, _, _ = h.tube([(x0, 3.4, z0), (x1, 2, z1), (x2, -.6, z2)], [w + .5, w, w * .7])
            h.put(m2 & ((h.a < 0) | (h.a == h.id("air"))), bark, .55)
    h.put(np.hypot(X, Z) + 0 * Y <= np.interp(np.arange(h.h), [17, 20, 27, 33, 35], [0, 3.6, 3.2, 2.7, 0])[None, :, None], bark, .55)
    # dead branches, mushrooms on some of them, a few last leaves
    for k in range(7):
        a, up = k * 51.4 + 12, 29 + (k * 3) % 5
        lift = 5 + 4 * h.grain[k, 0, 9]; far = 11 + 6 * h.grain[k, 1, 9]
        x1, z1 = polar(5, a + 6); x2, z2 = polar(far * .7, a - 8); x3, z3 = polar(far, a + 12)
        m, t, _ = h.tube([(0, up - 1, 0), (x1, up + lift * .25, z1), (x2, up + lift * .8, z2), (x3, up + lift * 1.35, z3)], [1.9, 1.5, 1.05, .45])
        h.put(m & (Y < h.h), bark, .55)
        for q, da in ((.5, 26), (.75, -30)):
            sx, sz = polar(far * q, a - 4); ex, ez = polar(far * q + 5, a + da); sy = up + lift * q
            m, _, _ = h.tube([(sx, sy, sz), ((sx + ex) / 2, sy + 2.4, (sz + ez) / 2), (ex, sy + 3.4, ez)], [.95, .75, .4])
            h.put(m, bark, .55)
            if k % 2 == (q > .6):
                crown = h.ball((ex, sy + 3.6, ez), 2.7, .6) & (h.a < 0)
                h.put(crown & (h.grain > .22), [(3, "pale_oak_leaves[persistent=true]"), (2, "dark_oak_leaves[persistent=true]")])
                for g in range(7):
                    lx, lz = round(ex + 4 * (h.grain[g, k, 3] - .5)), round(ez + 4 * (h.grain[g, k, 4] - .5))
                    ly = next((y for y in range(h.h - 1, 12, -1) if "leaves" in (h.get(lx, y, lz) or "") and h.get(lx, y - 1, lz) is None), None)
                    for d in range(1, 2 + int(5 * h.grain[g, k, 5])) if ly else ():
                        h.one(lx, ly - d, lz, "pale_hanging_moss[tip=false]")
                    if ly:
                        h.one(lx, ly - 2 - int(5 * h.grain[g, k, 5]), lz, "pale_hanging_moss[tip=true]")
    # shelves of fungus round the trunk and up two of the roots
    for k in range(11):
        a, y = k * 77 + 30, 18 + k * 1.45
        r0 = 3.4; x, z = polar(r0 + 1.4, a)
        cap = (np.hypot(X - x, Z - z) < 2.5 - .5 * (k % 3 == 0)) & (Y == round(y))
        h.put(cap & ((h.a < 0) | (h.a == h.id("air"))), "red_mushroom_block" if k % 3 else "brown_mushroom_block"); h.put(cap[:, ::1] & (np.hypot(X - x, Z - z) < .9), "mushroom_stem")
        h.put((np.hypot(X - x, Z - z) < 1.3) & (Y == round(y) - 1) & (h.a < 0), "verdant_froglight[axis=y]")
    # the heart that hangs over the floor
    c = (0, 14.4, 0)
    h.put(h.ball(c, 2.7), [(4, "mangrove_roots"), (2, "dark_oak_wood"), (3, "slime_block")]); h.put(h.ball(c, 1.9), "verdant_froglight[axis=y]")
    for k in range(5):
        x, z = polar(1.6, k * 72)
        m, _, _ = h.tube([(x, 15.5, z), (x * 1.7, 17.5, z * 1.7), (x * 1.3, 20.5, z * 1.3)], [.7, .8, 1.2]); h.put(m & ((h.a < 0) | (h.a == h.id("air"))), "dark_oak_wood")
    # strings of glowing berries and roots under the arches
    for k in range(64):
        x, z = polar(6 + 11 * h.grain[k % 45, 3, 11], k * 360 / 64 * 5 + 40 * h.grain[k % 45, 4, 11])
        x, z = round(x), round(z)
        y = next((y for y in range(9, 22) if h.solid(x, y, z)), None)
        if y is None or y - 1 < 7:
            continue
        n = min(1 + int(6 * h.grain[k % 45, 5, 11]), y - 7)
        lit = lambda q: str(bool((k + q) % 2)).lower()
        for q in range(1, n + 1):
            h.one(x, y - q, z, f"cave_vines_plant[berries={lit(q)}]" if k % 3 else "pale_hanging_moss[tip=false]")
        h.one(x, y - n - 1, z, "cave_vines[berries=true]" if k % 3 else "pale_hanging_moss[tip=true]")
    # standing stones, toadstools as big as huts, chests in the roots
    for a in (0, 90, 180, 270):
        for d in (-9, 9):
            x, z = polar(15.2, a + d); n = 4 + int(3 * h.grain[a // 45, 0, d]) if a else 5
            h.put((np.maximum(np.abs(X - x), np.abs(Z - z)) < .8) & (Y >= 1) & (Y <= n), [(3, "mossy_stone_bricks"), (1, "cracked_stone_bricks"), (1, "chiseled_stone_bricks")]); h.one(x, n + 1, z, "lantern[hanging=false]" if d > 0 else "moss_carpet")
    for a, y, r in ((46, 7, 3.4), (137, 6, 3.0), (226, 8, 3.6), (316, 5, 2.8)):
        x, z = polar(20.2, a)
        h.put((np.hypot(X - x, Z - z) < 1.1) & (Y >= 0) & (Y <= y), "mushroom_stem")
        v = np.sqrt((X - x) ** 2 + (Z - z) ** 2 + ((Y - y) * 1.7) ** 2)
        h.put((v < r) & (v > r - 1.4) & (Y >= y) & ((h.a < 0) | (h.a == h.id("air"))), [(5, "red_mushroom_block"), (1, "mushroom_stem")], 1); h.put((np.hypot(X - x, Z - z) < 1) & (Y == y - 1), "verdant_froglight[axis=y]")
    for a in (68, 158, 248):
        x, z = polar(16.6, a); h.chest(round(x), 2, round(z), facing(x, z), "sanctuary"); h.one(round(x), 1, round(z), "mud_bricks")
    empty = (h.a == h.ids["air"]) & (Y == 2) & (R > 3) & ~pool[:, 1:2].repeat(h.h, 1)
    h.put(empty & (h.soft > .62) & (h.grain > .3), "moss_carpet"); h.put(empty & (R > 9) & (h.grain > .968), "brown_mushroom"); h.put(empty & (R > 9) & (h.grain < .03), "red_mushroom"); h.put(empty & (R > 12) & (np.abs(h.grain - .5) < .012), "cobweb")
    h.put((np.abs(X) <= 2) & (Z >= 17) & h.slab(2, 6) & (Z < 22), "air"); h.put((np.abs(X) <= 2) & (Z >= 17) & (Z < 21) & floor, [(2, "mossy_stone_bricks"), (1, "mud_bricks")])
    h.lair("rotroot")
    return h


# ------------------------------------------------------------------ 5. the Storm Spire
def storm():
    h = Hall(22, 44, 53)
    X, Y, Z, R, A = h.X, h.Y, h.Z, h.R, h.A
    stone = [(4, "tuff_bricks"), (2, "polished_tuff"), (1.6, "tuff"), (1, "chiseled_tuff_bricks"), (1, "stone_bricks")]
    new, aged, old, oldest = ([(3, f"waxed_{a}cut_copper"), (1, f"waxed_{b}")] for a, b in (("", "copper_block"), ("exposed_", "exposed_copper"), ("weathered_", "weathered_copper"), ("oxidized_", "oxidized_copper")))
    floor = Y == 1
    h.put((R <= 18.4) & h.slab(2, 14), "air")
    h.put((R <= 20.6 + (h.wide[:, :1] - .5) * 1.6) & (Y == 0), [(2, "tuff_bricks"), (2, "tuff"), (1, "cobblestone")]); h.put((R <= 19.4) & floor, stone)
    h.put((R > 18.6) & (R <= 19.6) & floor, "tuff_brick_slab[type=bottom]")
    # the floor: a rose of the winds in four ages of copper
    star = lambda n, off, outer, inner: R < inner + (outer - inner) * np.clip(1 - np.abs(((A + off + 180 / n) % (360 / n)) - 180 / n) / (150 / n), 0, 1) ** 1.6
    h.put(floor & (R <= 15), [(3, "polished_tuff"), (2, "tuff_bricks"), (1, "smooth_stone")])
    h.put(floor & star(8, 22.5, 12.4, 4), oldest); h.put(floor & star(8, 0, 14.4, 3.6), old); h.put(floor & star(4, 0, 14.6, 2.6), aged); h.put(floor & (R < 3), new); h.put(floor & (R < 1.5), "ochre_froglight[axis=y]")
    h.put(floor & (np.abs(R - 15.4) < .55), oldest)
    for k in range(16):
        x, z = polar(16.7, k * 22.5); h.one(x, 1, z, "waxed_copper_bulb[lit=true,powered=false]")
    # eight needles, each ending in a rod that calls the lightning
    heights = [14, 19, 14, 21, 21, 14, 19, 14]
    tops = []
    for k, top in enumerate(heights):
        a = 22.5 + 45 * k
        x, z = polar(18.8, a)
        d = np.maximum(np.abs(X - x), np.abs(Z - z)); d = np.maximum(d, (np.abs(X - x) + np.abs(Z - z)) * .74)
        w = np.interp(np.arange(h.h), [1, 3, 4, top, top + 1], [2.9, 2.6, 1.9, 1.0, -1])[None, :, None]
        m = (d <= w) & (Y >= 1)
        h.put(m, stone)
        for y, mat in ((4, oldest), (8, old), (12, aged), (16, aged), (20, new)):
            h.put((d <= w + .55) & (Y == y) & (y < top - 1), mat)
        h.put(m & (Y >= top - 1), new); h.one(round(x), top + 1, round(z), "waxed_lightning_rod[facing=up]"); h.one(round(x), top + 2, round(z), "waxed_lightning_rod[facing=up]")
        inward = polar(18.8 - 2.2, a); h.one(inward[0], 6, inward[1], "waxed_copper_bulb[lit=true,powered=false]")
        tops.append((x, top, z, a))
    # the sphere of rings: four arms hold it over the floor, and an eye burns in it
    c = np.array([0, 27.0, 0])
    v = h.P - c
    dist = np.linalg.norm(v, axis=-1)
    for normal, r, w, mat in (((.38, .92, 0), 12.6, 1.05, old), ((-.75, .25, .6), 10.4, .95, aged), ((.2, -.35, .92), 8.2, .85, new)):
        n = np.array(normal) / np.linalg.norm(normal)
        flat = np.abs(v @ n)
        h.put((flat < w) & (np.abs(dist - r) < .85), mat)
        side = np.cross(n, [0, 0, 1.0]); side /= np.linalg.norm(side); up = np.cross(n, side)
        for q in range(6):
            p = c + r * (side * math.cos(q * math.pi / 3) + up * math.sin(q * math.pi / 3))
            h.put(h.ball(p, 1.25), "waxed_copper_bulb[lit=true,powered=false]" if q % 2 else "waxed_chiseled_copper")
    h.put(h.ball(c, 3.7), [(4, "yellow_stained_glass"), (2, "orange_stained_glass"), (1, "white_stained_glass")]); h.put(h.ball(c, 2.7), "ochre_froglight[axis=y]"); h.put(h.ball(c, 4.2) & (np.abs(v[..., 0]) < .6) & (np.abs(v[..., 1]) < 3.4) & (v[..., 2] > 2), "black_stained_glass")
    for x, top, z, a in tops:
        if top < 19:
            continue
        s = 1 if top == 21 else .97
        px, pz = polar(12.8, a)
        m, t, _ = h.tube([(x, top - 3, z), (x * .98, top + 3, z * .98), (px * 1.1, 27 if top == 21 else 25.6, pz * 1.1)], [1.0, .9, .8])
        h.put(m & (h.a < 0), old)
    path = [(0, 23.4, 0), (1.8, 21.4, .6), (-.8, 20, -.6), (1.2, 18, .4), (-.6, 16.4, 0), (.4, 15, 0)]  # a bolt that never falls
    for p, q in zip(path, path[1:]):
        for t in np.linspace(0, 1, 9):
            x, y, z = (a + (b - a) * t for a, b in zip(p, q)); h.one(x, round(y), z, "ochre_froglight[axis=y]")
    # chains from the lower ring, an altar in the back, broken stones
    for k in range(10):
        a = k * 36 + 9
        x, z = polar(12.4, a); x, z = round(x), round(z)
        y = next((y for y in range(16, 40) if h.solid(x, y, z)), None)
        if y:
            h.hang(x, y - 1, z, 2 + k * 3 % 5, "waxed_copper_chain[axis=y]", "waxed_copper_lantern[hanging=true]")
    for y, x1, z0 in ((2, 5, -13), (3, 4, -14), (4, 3, -15)):
        h.put((Y == y) & (np.abs(X) <= x1) & (Z <= z0) & (Z >= -18), stone); h.put((Y == y) & (np.abs(X) <= x1 - 1) & (Z == z0), "tuff_brick_stairs[facing=north,half=bottom]")
    h.put((np.abs(X) <= 1) & (Y == 5) & (Z == -17), "waxed_chiseled_copper"); h.one(0, 6, -17, "amethyst_cluster[facing=up]"); h.chest(-2, 5, -17, "south", "storm"); h.chest(2, 5, -17, "south", "storm"); h.chest(-15, 2, 3, "east", "storm")
    for s in (-1, 1):
        h.put(h.box(s * 4, s * 4, 4, 7, -17, -17), "polished_tuff_wall"); h.one(s * 4, 8, -17, "waxed_copper_lantern[hanging=false]")
        h.put(h.box(s * 4 - 1, s * 4 + 1, 1, 3, 18, 20), stone); h.put(h.box(s * 4, s * 4, 4, 6, 19, 19), "tuff_brick_wall"); h.one(s * 4, 7, 19, "waxed_copper_bulb[lit=true,powered=false]")
    h.put(floor & (np.abs(X) <= 2) & (Z >= 17) & (Z <= 19), "polished_tuff"); h.put(floor & (np.abs(X) <= 2) & (Z == 20), "tuff_brick_stairs[facing=north,half=bottom]")
    empty = (Y == 2) & (h.a == h.ids["air"]) & (R > 14)
    h.put(empty & (h.grain > .965), "tuff_brick_slab[type=bottom]"); h.put(empty & (h.grain < .02), "waxed_oxidized_lightning_rod[facing=east]")
    h.lair("voltar")
    return h


HALLS = {  # name: how it is built, whose it is, where it stands, what it is called
    "forge": (forge, "gromm", ["#minecraft:is_mountain", "#minecraft:is_hill", "minecraft:taiga", "minecraft:old_growth_pine_taiga", "minecraft:old_growth_spruce_taiga", "minecraft:cherry_grove"], ("Забытая кузница", "Forgotten Forge")),
    "citadel": (citadel, "ignar", ["minecraft:desert", "#minecraft:is_badlands"], ("Пепельная цитадель", "Ashen Citadel")),
    "spire": (spire, "krista", ["minecraft:snowy_plains", "minecraft:ice_spikes", "minecraft:snowy_taiga", "minecraft:grove"], ("Ледяной шпиль", "Ice Spire")),
    "sanctuary": (sanctuary, "rotroot", ["minecraft:swamp", "minecraft:mangrove_swamp", "minecraft:dark_forest", "minecraft:pale_garden", "#minecraft:is_jungle", "minecraft:forest"], ("Святилище корней", "Sanctuary of Roots")),
    "storm": (storm, "voltar", ["minecraft:plains", "minecraft:sunflower_plains", "minecraft:savanna", "minecraft:savanna_plateau", "minecraft:birch_forest", "minecraft:flower_forest"], ("Грозовой шпиль", "Storm Spire")),
}
LOOT = {  # what its chests hold besides bread and iron: (item, from, to, weight)
    "forge": [("zb:titanium_ingot", 1, 3, 8), ("zb:mythril_ingot", 1, 2, 4), ("zb:sapphire_gem", 1, 3, 6), ("minecraft:amethyst_shard", 3, 8, 8), ("minecraft:diamond", 1, 2, 4)],
    "citadel": [("zb:ruby_gem", 1, 4, 9), ("zb:adamant_ingot", 1, 1, 2), ("minecraft:gold_ingot", 3, 8, 9), ("minecraft:blaze_powder", 2, 6, 6), ("minecraft:golden_apple", 1, 1, 4)],
    "spire": [("zb:silver_ingot", 2, 6, 9), ("zb:sapphire_gem", 1, 4, 8), ("zb:cobalt_ingot", 1, 3, 6), ("minecraft:diamond", 1, 2, 4), ("minecraft:blue_ice", 2, 6, 5)],
    "sanctuary": [("zb:amber_gem", 2, 6, 10), ("minecraft:emerald", 2, 6, 7), ("zb:cobalt_ingot", 1, 3, 6), ("minecraft:glow_berries", 3, 9, 6), ("minecraft:golden_carrot", 2, 5, 5)],
    "storm": [("zb:titanium_ingot", 1, 3, 7), ("zb:astral_gem", 1, 1, 2), ("minecraft:copper_ingot", 6, 14, 8), ("minecraft:ender_pearl", 1, 3, 6), ("minecraft:lightning_rod", 1, 2, 4)],
}
COMMON = [("minecraft:iron_ingot", 2, 6, 10), ("minecraft:bread", 2, 5, 8), ("minecraft:cooked_beef", 2, 5, 7), ("minecraft:experience_bottle", 2, 6, 6), ("minecraft:arrow", 6, 16, 6), ("zb:amber_gem", 1, 3, 5)]
_built = {}


def built(name):
    if name not in _built:
        _built[name] = HALLS[name][0]().pieces(name)
    return _built[name]


def files(w, raw, lang):
    from foes import FOE
    base = f"data/{ID}/worldgen"
    for i, (n, (_, boss, home, names)) in enumerate(HALLS.items()):
        for part, data in built(n).items():
            raw(f"data/{ID}/structure/{part}.nbt", data)
            w(f"{base}/template_pool/{part}.json", {"elements": [{"element": {"element_type": "minecraft:single_pool_element", "location": f"{ID}:{part}", "processors": {"processors": []}, "projection": "rigid"}, "weight": 1}], "fallback": "minecraft:empty"})
        w(f"data/{ID}/tags/worldgen/biome/hall_{n}.json", {"values": home})
        w(f"{base}/structure/{n}.json", {"type": "minecraft:jigsaw", "biomes": f"#{ID}:hall_{n}", "max_distance_from_center": 80, "project_start_to_heightmap": "WORLD_SURFACE_WG", "size": 1,
                                         "spawn_overrides": {"monster": {"bounding_box": "full", "spawns": [{"type": f"{ID}:{FOE[boss]['guards']}", "count": 1, "weight": 1}]}},
                                         "start_height": {"absolute": 0}, "start_pool": f"{ID}:{n}", "step": "surface_structures", "terrain_adaptation": "beard_thin", "use_expansion_hack": False})
        entry = lambda item, lo, hi, weight: {"type": "minecraft:item", "name": item.replace("zb:", ID + ":"), "weight": weight, "modifier": [{"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]}
        w(f"data/{ID}/loot_table/chests/{n}.json", {"type": "minecraft:chest", "pools": [{"rolls": {"type": "minecraft:uniform", "min": 2, "max": 4}, "entries": [entry(*e) for e in LOOT[n]]}, {"rolls": {"type": "minecraft:uniform", "min": 3, "max": 5}, "entries": [entry(*e) for e in COMMON]}], "random_sequence": f"{ID}:chests/{n}"})
        lang["ru_ru"][f"{ID}.hall.{n}"], lang["en_us"][f"{ID}.hall.{n}"] = names
    w(f"{base}/structure_set/halls.json", {"placement": {"type": "minecraft:random_spread", "salt": 260326017, "separation": 14, "spacing": 34, "exclusion_zone": {"chunk_count": 6, "other_set": "minecraft:villages"}}, "structures": [{"structure": f"{ID}:{n}", "weight": 1} for n in HALLS]})


if __name__ == "__main__":
    import pathlib
    import sys
    import time
    blocks = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
    known = {p.stem for p in blocks.glob("*.json")} if blocks else None
    for n in sys.argv[2:] or HALLS:
        t = time.time()
        h = HALLS[n][0]()
        d = b"".join(h.pieces(n).values())
        ids = {b.split("[")[0] for b in (h.names[i] for i in set(h.a[h.a >= 0].tolist()))}
        print(f"{n}: {len(d) // 1024} KiB, {(h.a >= 0).sum()} blocks ({(h.a == h.ids.get('air', -9)).sum()} of air), {time.time() - t:.1f} s, unknown: {sorted(i for i in ids if known and ':' not in i and i not in known)}")
