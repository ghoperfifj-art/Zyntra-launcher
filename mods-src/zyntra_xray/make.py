"""Zyntra X-Ray for Horizon: writes pack/ (a resource pack) and shader/ (a Horizon shader pack).

Neither needs the game rebuilt. The resource pack changes nothing a player sees: it only makes an ore keep the
faces that touch rock, which the game otherwise leaves out. The shader draws nothing but the ores, so picking it
shows them through everything. The launcher picks and unpicks it on the X key; it also tells the game that ores
are no solid blocks, or those with rock on all sides would be left out before their models are read (src/xray.rs).

    python make.py        (needs Pillow, for the icon)
"""
import json, pathlib, shutil
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).parent
BEASTS = ROOT.parent / "zyntra_beasts/assets/zyntra_beasts"
# Material ids of the shader: the game's own ores, then the mod's, then lava.
VANILLA = [  # name, colour, blocks
    ("coal", (0.46, 0.49, 0.57), ["coal_ore", "deepslate_coal_ore"]),
    ("iron", (0.95, 0.75, 0.60), ["iron_ore", "deepslate_iron_ore", "raw_iron_block"]),
    ("copper", (0.95, 0.49, 0.31), ["copper_ore", "deepslate_copper_ore", "raw_copper_block"]),
    ("gold", (1.00, 0.84, 0.18), ["gold_ore", "deepslate_gold_ore", "nether_gold_ore", "raw_gold_block"]),
    ("redstone", (1.00, 0.17, 0.13), ["redstone_ore", "deepslate_redstone_ore"]),
    ("lapis", (0.24, 0.40, 1.00), ["lapis_ore", "deepslate_lapis_ore"]),
    ("diamond", (0.33, 0.98, 0.95), ["diamond_ore", "deepslate_diamond_ore"]),
    ("emerald", (0.18, 0.95, 0.36), ["emerald_ore", "deepslate_emerald_ore"]),
    ("quartz", (0.97, 0.94, 0.88), ["nether_quartz_ore"]),
    ("debris", (0.80, 0.46, 0.38), ["ancient_debris"]),
]
MOD = {  # Zyntra Beasts' ores
    "amber": (1.00, 0.66, 0.10), "silver": (0.80, 0.86, 0.95), "cobalt": (0.12, 0.60, 1.00), "ruby": (0.98, 0.08, 0.40), "sapphire": (0.40, 0.30, 1.00),
    "titanium": (0.62, 0.73, 0.80), "mythril": (0.45, 1.00, 0.80), "adamant": (0.86, 0.10, 0.66), "astral": (0.74, 0.46, 1.00),
}
LAVA = 40
SIDES = ("down", "up", "north", "south", "west", "east")


def w(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text if isinstance(text, str) else json.dumps(text, separators=(",", ":"), ensure_ascii=False), encoding="utf-8", newline="\n")


def cube(texture, culled=False):
    """A whole block; without `cullface` a face is drawn whatever stands beside it."""
    top = {"end": "#end", "side": "#side"}
    of = lambda s: texture if isinstance(texture, str) else top["end" if s in ("down", "up") else "side"]
    return {"from": [0, 0, 0], "to": [16, 16, 16], "faces": {s: {"uv": [0, 0, 16, 16], "texture": of(s), **({"cullface": s} if culled else {})} for s in SIDES}}


def main():
    for d in ("pack", "shader"):
        shutil.rmtree(ROOT / d, ignore_errors=True)
    w("pack/pack.mcmeta", {"pack": {"description": "Zyntra X-Ray: руды видны рентгену со всех сторон", "pack_format": 15, "supported_formats": [15, 999], "min_format": 15, "max_format": 999}})
    model = lambda name, value: w(f"pack/assets/zyntra_xray/models/block/{name}.json", value)
    base = "minecraft:block/block"
    model("cube", {"parent": base, "textures": {"particle": "#all"}, "elements": [cube("#all")]})
    model("column", {"parent": base, "textures": {"particle": "#side"}, "elements": [cube(None)]})
    model("layered", {"parent": base, "elements": [cube(None, culled=True), cube("#ore")]})
    materials = []
    for name, colour, blocks in VANILLA:
        materials.append((name, colour, [f"block/{b}{t}" for b in blocks for t in (("_side", "_top") if b == "ancient_debris" else ("",))]))
        for b in blocks:
            if b == "ancient_debris":
                model(b, {"parent": "zyntra_xray:block/column", "textures": {"side": f"minecraft:block/{b}_side", "end": f"minecraft:block/{b}_top"}})
            else:
                model(b, {"parent": "zyntra_xray:block/cube", "textures": {"all": f"minecraft:block/{b}"}})
            w(f"pack/assets/minecraft/blockstates/{b}.json", {"variants": {"": {"model": f"zyntra_xray:block/{b}"}}})
    # Zyntra Beasts' ores are rock with the ore's specks over it: the specks alone go on every side.
    for state in sorted((BEASTS / "blockstates").glob("*_ore.json")):
        b = state.stem
        own = json.loads((BEASTS / f"models/block/{b}.json").read_text(encoding="utf-8"))
        assert own["parent"] == "zyntra_beasts:block/ore", b
        model(f"beasts/{b}", {"parent": "zyntra_xray:block/layered", "textures": own["textures"]})
        w(f"pack/assets/zyntra_beasts/blockstates/{b}.json", {"variants": {"": {"model": f"zyntra_xray:block/beasts/{b}"}}})
    for png in sorted((BEASTS / "textures/block").glob("*_ore_overlay.png")):
        name = png.name.removesuffix("_ore_overlay.png")
        materials.append((name, MOD[name], [f"zyntra_beasts:block/{name}_ore_overlay"]))
    assert len(materials) < LAVA

    toml = '''schema = 1
id = "zyntra_xray"
name = "Zyntra X-Ray"
version = "1.0.0"
api = "0.1"
description = "Рентген: из всего мира видны только руды, каждая своим цветом. В лаунчере Zyntra включается клавишей X."
authors = ["Zyntra Launcher"]
license = "MIT"

[sky]
file = "sky.wgsl"
clouds = false
sun = false
stars = false

[material]
file = "material.wgsl"
fog = false

[vertex]
file = "vertex.wgsl"

[budget]
gpu_ms = 0.5
'''
    for i, (name, _, sprites) in enumerate(materials, 1):
        toml += f"\n# {name}\n[[materials]]\nid = {i}\nsprites = {json.dumps(sprites)}\n"
    toml += f'\n# lava, so that nobody digs into it\n[[materials]]\nid = {LAVA}\nsprites = ["block/lava_still", "block/lava_flow"]\n'
    w("shader/horizon-shaders.toml", toml)
    w("shader/sky.wgsl", '''// A dark room, day and night, for the ores to stand out in.
fn sky(input: SkyInput) -> vec4<f32> {
    let up = input.direction.y * 0.5 + 0.5;
    return vec4<f32>(mix(vec3<f32>(0.018, 0.022, 0.036), vec3<f32>(0.050, 0.066, 0.108), up * up), 1.0);
}
''')
    w("shader/vertex.wgsl", '''// What is neither ore nor lava is drawn nowhere: all its corners meet in one point far below.
fn vertex(input: VertexInput) -> vec3<f32> {
    if (input.material == 0u) {
        return vec3<f32>(0.0, -10000.0, 0.0);
    }
    return input.position;
}
''')
    cases = "\n".join(f"        case {i}u: {{ return vec3<f32>({c[0]:.2f}, {c[1]:.2f}, {c[2]:.2f}); }} // {n}" for i, (n, c, _) in enumerate(materials, 1))
    w("shader/material.wgsl", f'''// Ores in their own colours, as bright in a dark cave as in the sun: the picture near by, the plain colour from afar,
// and a bright rim on every block. Lava is a thin net that hides nothing.
fn colour_of(id: u32) -> vec3<f32> {{
    switch id {{
{cases}
        default: {{ return vec3<f32>(1.0, 1.0, 1.0); }}
    }}
}}

fn material(input: MaterialInput) -> Surface {{
    let p = input.position + frame.camera_position;
    let n = abs(input.normal);
    let dist = length(input.position);
    if (input.material == {LAVA}u) {{
        if (fract((p.x + p.y + p.z) * 0.5) > 0.10 + dist * 0.0012) {{
            discard;
        }}
        return Surface(vec4<f32>(0.80, 0.29, 0.05, 1.0));
    }}
    var at = p.xy;
    if (n.y > 0.5) {{
        at = p.xz;
    }} else if (n.x > 0.5) {{
        at = p.zy;
    }}
    let e = abs(fract(at) - 0.5);
    let rim = 0.045 + dist * 0.0012;
    let edge = smoothstep(0.5 - rim * 1.5, 0.5 - rim, max(e.x, e.y));
    let own = colour_of(input.material);
    let far = smoothstep(10.0, 44.0, dist);
    let picture = mix(own * 0.30, input.albedo.rgb, input.albedo.a);
    let face = mix(picture, own, 0.22 + 0.50 * far);
    let shade = (0.74 + 0.26 * n.y + 0.10 * n.x) * mix(1.0, 0.62, smoothstep(40.0, 200.0, dist));
    return Surface(vec4<f32>(mix(face, own * 1.1 + 0.06, edge * 0.9) * shade, 1.0));
}}
''')
    icon = Image.new("RGBA", (128, 128), (12, 15, 26, 255))
    d = ImageDraw.Draw(icon)
    pick = {n: c for n, c, _ in materials}
    for (x, y, s), n in (((14, 62, 26), "diamond"), ((58, 20, 30), "gold"), ((84, 74, 24), "emerald"), ((40, 94, 18), "redstone"), ((22, 18, 20), "lapis")):
        c = tuple(int(v * 255) for v in pick[n])
        d.rectangle((x, y, x + s, y + s), fill=tuple(v // 3 for v in c) + (255,), outline=c + (255,), width=3)
    icon.save(ROOT / "shader/icon.png")
    print(len(materials), "ores:", ", ".join(m[0] for m in materials), "|", sum(1 for p in (ROOT / "pack").rglob("*.json")), "files in the pack")


main()
