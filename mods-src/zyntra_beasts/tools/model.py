"""Boxes with painted faces on turning bones: writes them as an item model with one texture, and draws them for pictures."""
import contextlib
import math

import numpy as np
from PIL import Image

FACES = {  # face: (axis across, axis down, normal) as the game lays a face's picture out
    "north": ((-1, 0, 0), (0, -1, 0), (0, 0, -1)), "south": ((1, 0, 0), (0, -1, 0), (0, 0, 1)),
    "west": ((0, 0, 1), (0, -1, 0), (-1, 0, 0)), "east": ((0, 0, -1), (0, -1, 0), (1, 0, 0)),
    "up": ((1, 0, 0), (0, 0, 1), (0, 1, 0)), "down": ((1, 0, 0), (0, 0, -1), (0, -1, 0)),
}


def turning(angle, axis, origin):
    a, m, i = math.radians(angle), np.eye(4), "xyz".index(axis)
    j, k = (i + 1) % 3, (i + 2) % 3
    m[j, j] = m[k, k] = math.cos(a)
    m[j, k], m[k, j] = -math.sin(a), math.sin(a)
    o = np.array(origin, float)
    m[:3, 3] = o - m[:3, :3] @ o
    return m


def moving(x, y, z):
    m = np.eye(4)
    m[:3, 3] = x, y, z
    return m


class Model:
    def __init__(s, density=2, size=64, fit=1.0):
        """fit: the model is written this many times smaller about its feet, to stay inside the game's bounds."""
        s.density, s.size, s.fit, s.boxes, s.at, s.stack = density, size, fit, [], {}, [np.eye(4)]

    @contextlib.contextmanager
    def bone(s, *turns, shift=(0, 0, 0)):
        """Everything added inside is turned by every (angle, axis, origin), the last one first."""
        m = s.stack[-1] @ moving(*shift)
        for t in turns:
            m = m @ turning(*t)
        s.stack.append(m)
        yield s
        s.stack.pop()

    def box(s, name, lo, hi, mat, turn=None, skip=(), glow=0, tex=None):
        """turn: (angle, axis, origin). The same name in another pose keeps the same place in the texture."""
        m = s.stack[-1] @ turning(*turn) if turn else s.stack[-1]
        lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
        s.boxes.append(dict(name=tex or name, lo=lo, hi=hi, mat=mat, m=m, skip=skip, glow=glow))

    def mirror(s, name, lo, hi, mat, turn=None, skip=(), glow=0, middle=8):
        """The box and its twin on the other side of the middle."""
        s.box(name + "_l", lo, hi, mat, turn, skip, glow)
        t = turn and ((turn[0] if turn[1] == "x" else -turn[0]), turn[1], (2 * middle - turn[2][0], turn[2][1], turn[2][2]))
        s.box(name + "_r", (2 * middle - hi[0], lo[1], lo[2]), (2 * middle - lo[0], hi[1], hi[2]), mat, t, skip, glow)

    def dims(s, b, f):
        w, h, d = b["hi"] - b["lo"]
        return {"north": (w, h), "south": (w, h), "west": (d, h), "east": (d, h), "up": (w, d), "down": (w, d)}[f]

    def shown(s, b):
        """The faces a box has: a flat one has only its two sides."""
        return [f for f in FACES if f not in b["skip"] and min(s.dims(b, f)) > 1e-6]

    def layout(s, frames=()):
        """Gives every face of every named box its own place: rows of equal height, tallest first."""
        want = {}
        for m in (s, *frames):
            for b in m.boxes:
                for f in s.shown(b):
                    w, h = s.dims(b, f)
                    want[(b["name"], f)] = (max(1, round(w * s.density)), max(1, round(h * s.density)), b["mat"])
        x = y = row = 0
        for key, (w, h, mat) in sorted(want.items(), key=lambda k: (-k[1][1], -k[1][0], k[0])):
            if x + w > s.size:
                x, y, row = 0, y + row, 0
            assert y + h <= s.size, f"the texture is full at {key}: {y + h} > {s.size}"
            s.at[key] = (x, y, w, h, mat)
            x, row = x + w, max(row, h)
        for m in frames:
            m.at = s.at
        return s

    def texture(s, paint):
        """paint(material, face, w, h, name) -> a picture as an array h x w x 4 of 0..255."""
        im = np.zeros((s.size, s.size, 4), np.uint8)
        for (name, f), (x, y, w, h, mat) in s.at.items():
            im[y:y + h, x:x + w] = np.clip(paint(mat, f, w, h, name), 0, 255).astype(np.uint8)
        s.image = Image.fromarray(im, "RGBA")
        return s.image

    def json(s, texture, display=None, tint=False, **more):
        k, elements = 16 / s.size, []
        r = lambda v: round(float(v), 3) + 0.0
        fit = lambda p: np.array([8 + (p[0] - 8) * s.fit, p[1] * s.fit, 8 + (p[2] - 8) * s.fit])
        for b in s.boxes:
            q, half = b["m"][:3, :3], (b["hi"] - b["lo"]) / 2 * s.fit
            c = fit(q @ ((b["hi"] + b["lo"]) / 2) + b["m"][:3, 3])
            lo, hi = c - half, c + half
            assert lo.min() >= -16 and hi.max() <= 32, f"{b['name']} is outside the game's bounds: {lo} {hi}"
            e = {"from": [r(v) for v in lo], "to": [r(v) for v in hi]}
            if not np.allclose(q, np.eye(3), atol=1e-5):  # the game turns by x, then y, then z
                y = math.asin(max(-1, min(1, -q[2, 0])))
                x, z = math.atan2(q[2, 1], q[2, 2]), math.atan2(q[1, 0], q[0, 0])
                a = {n: r(math.degrees(v)) for n, v in zip("xyz", (x, y, z))}
                on = [n for n in a if a[n]]
                o = [r(v) for v in c]
                e["rotation"] = {"origin": o, "axis": on[0], "angle": a[on[0]]} if len(on) == 1 else {"origin": o, **a}
            if b["glow"]:
                e["light_emission"] = b["glow"]
            e["faces"] = {}
            for f in s.shown(b):
                x, y, w, h, _ = s.at[(b["name"], f)]
                e["faces"][f] = {"uv": [r(x * k), r(y * k), r((x + w) * k), r((y + h) * k)], "texture": "#0", **({"tintindex": 0} if tint else {})}
            elements.append(e)
        out = {"textures": {"0": texture, "particle": texture}, "elements": elements, **more}
        if display:
            out["display"] = display
        return out

    def render(s, size, scale, yaw=35, pitch=20, centre=(8, 8, 8), sharp=1):
        """The model as a picture, lit as the game lights it. yaw 0 looks at its north side, which is its front."""
        tex = np.asarray(s.image).astype(float)
        w, h = (size, size) if isinstance(size, int) else size
        w, h, scale = w * sharp, h * sharp, scale * sharp
        out, depth = np.zeros((h, w, 4)), np.full((h, w), -1e9)
        cy, sy, cp, sp = (f(math.radians(a)) for a in (yaw, pitch) for f in (math.cos, math.sin))
        # seen from the front: the x and z axes point the other way
        view = np.array([[-cy, 0, -sy], [-sy * sp, cp, cy * sp], [sy * cp, sp, -cy * cp]])
        c0 = np.array(centre, float)

        def at(p):
            v = view @ (p - c0)
            return np.array([w / 2 + v[0] * scale, h / 2 - v[1] * scale, v[2]])

        for b in s.boxes:
            q, t = b["m"][:3, :3], b["m"][:3, 3]
            size3, middle = b["hi"] - b["lo"], (b["hi"] + b["lo"]) / 2
            for f in s.shown(b):
                ax, dn, n = (np.array(v, float) for v in FACES[f])
                mid = middle + n * size3 / 2
                a, d = ax * abs(ax @ size3), dn * abs(dn @ size3)
                corner = mid - a / 2 - d / 2
                p0, pa, pd = (at(q @ p + t) for p in (corner, corner + a, corner + d))
                va, vd = pa - p0, pd - p0
                det = va[0] * vd[1] - va[1] * vd[0]
                if det <= 1e-6:  # facing away
                    continue
                xs, ys = [p0[0], pa[0], pd[0], pa[0] + vd[0]], [p0[1], pa[1], pd[1], pa[1] + vd[1]]
                x0, x1, y0, y1 = max(0, int(min(xs))), min(w, int(max(xs)) + 2), max(0, int(min(ys))), min(h, int(max(ys)) + 2)
                if x0 >= x1 or y0 >= y1:
                    continue
                gy, gx = np.mgrid[y0:y1, x0:x1] + 0.5
                qx, qy = gx - p0[0], gy - p0[1]
                i, j = (qx * vd[1] - qy * vd[0]) / det, (va[0] * qy - va[1] * qx) / det
                tx, ty, tw, th, _ = s.at[(b["name"], f)]
                c = tex[np.clip(ty + (j * th).astype(int), 0, s.size - 1), np.clip(tx + (i * tw).astype(int), 0, s.size - 1)]
                z = p0[2] + i * va[2] + j * vd[2]
                m = (i >= 0) & (i < 1) & (j >= 0) & (j < 1) & (c[..., 3] > 20) & (z > depth[y0:y1, x0:x1])
                wn = q @ n
                light = 1.0 if b["glow"] else min(1.0, 0.62 + 0.38 * max(0, wn[1]) + 0.22 * abs(wn[2]) + 0.08 * abs(wn[0]) - 0.1 * max(0, -wn[1]))
                out[y0:y1, x0:x1][m] = c[m] * light
                out[y0:y1, x0:x1][m, 3] = 255
                depth[y0:y1, x0:x1][m] = z[m]
        im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
        return im.resize((w // sharp, h // sharp), Image.LANCZOS) if sharp > 1 else im
