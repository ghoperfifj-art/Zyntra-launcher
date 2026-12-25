"""The nine ores: blocks, gems and ingots, tools, armour, recipes, drops and where they lie in the ground."""
from PIL import Image

import armour
import gear
import stones

ID = "zyntra_beasts"

# name: Russian names (ore, material, genitive), English, kind and place, then the numbers.
# tier: what a pickaxe must be to mine it. tool: (mining speed, uses, enchantability, mining tier).
# dmg: added damage of sword, pickaxe, axe, shovel. armour: helmet, chest, legs, boots, toughness, knockback, uses factor.
ORES = {
    "amber": dict(ru=("Янтарная руда", "Янтарь", "янтаря", "Янтарный"), en="Amber", gem=True, base="overworld", tier="stone",
                  tool=(7.0, 260, 22, "iron"), dmg=(4.5, 2.5, 8.0, 3.0), armour=(2, 5, 4, 2, 0, 0, 14), light=0,
                  places=[(14, 5, "uniform", 40, 130, 0.0, "#minecraft:is_overworld")],
                  ench={"sword": {"knockback": 1}, "pickaxe": {"silk_touch": 1}}, block_hard=4),
    "silver": dict(ru=("Серебряная руда", "Серебряный слиток", "серебра", "Серебряный"), en="Silver", gem=False, base="overworld", tier="stone",
                   tool=(7.5, 420, 18, "iron"), dmg=(5.0, 3.0, 8.0, 3.5), armour=(2, 6, 5, 2, 0.5, 0, 18), light=0,
                   places=[(7, 7, "trapezoid", -16, 72, 0.0, "#minecraft:is_overworld")],
                   ench={"sword": {"smite": 3}, "axe": {"smite": 2}}, block_hard=5),
    "cobalt": dict(ru=("Кобальтовая руда", "Кобальтовый слиток", "кобальта", "Кобальтовый"), en="Cobalt", gem=False, base="overworld", tier="iron",
                   tool=(9.5, 900, 14, "diamond"), dmg=(5.5, 3.5, 8.0, 4.0), armour=(3, 7, 5, 2, 1, 0, 25), light=0,
                   places=[(6, 6, "trapezoid", -64, 32, 0.0, "#minecraft:is_overworld")],
                   ench={"pickaxe": {"efficiency": 2}, "shovel": {"efficiency": 2}, "axe": {"efficiency": 2}}, block_hard=5),
    "ruby": dict(ru=("Рубиновая руда", "Рубин", "рубина", "Рубиновый"), en="Ruby", gem=True, base="overworld", tier="iron",
                 tool=(8.5, 1500, 14, "diamond"), dmg=(6.5, 4.0, 8.5, 4.5), armour=(3, 8, 6, 3, 2, 0, 33), light=0,
                 places=[(4, 5, "trapezoid", -80, 24, 0.3, "#minecraft:is_overworld")],
                 ench={"sword": {"fire_aspect": 1}}, block_hard=5),
    "sapphire": dict(ru=("Сапфировая руда", "Сапфир", "сапфира", "Сапфировый"), en="Sapphire", gem=True, base="overworld", tier="iron",
                     tool=(9.0, 1700, 16, "diamond"), dmg=(6.0, 4.0, 8.0, 4.5), armour=(3, 8, 6, 3, 2, 0, 33), light=0,
                     places=[(4, 5, "trapezoid", -80, 24, 0.3, "#minecraft:is_overworld")],
                     ench={"sword": {"looting": 1}, "pickaxe": {"fortune": 1}}, block_hard=5),
    "titanium": dict(ru=("Титановая руда", "Титановый слиток", "титана", "Титановый"), en="Titanium", gem=False, base="overworld", tier="iron",
                     tool=(9.0, 3200, 9, "netherite"), dmg=(7.0, 4.5, 9.0, 5.0), armour=(3, 8, 6, 3, 3, 0.1, 45), light=0,
                     places=[(3, 5, "uniform", -64, -20, 0.3, "#minecraft:is_overworld")],
                     ench={}, block_hard=8),
    "mythril": dict(ru=("Мифриловая руда", "Мифриловый слиток", "мифрила", "Мифриловый"), en="Mythril", gem=False, base="overworld", tier="diamond",
                    tool=(11.0, 2200, 25, "netherite"), dmg=(7.0, 5.0, 9.0, 5.5), armour=(3, 8, 6, 3, 2.5, 0, 38), light=3,
                    places=[(9, 4, "uniform", 80, 240, 0.0, "#minecraft:is_mountain"), (2, 3, "uniform", -64, -36, 0.5, "#minecraft:is_overworld")],
                    ench={}, block_hard=6),
    "adamant": dict(ru=("Адамантовая руда", "Адамантовый слиток", "адаманта", "Адамантовый"), en="Adamant", gem=False, base="nether", tier="diamond",
                    tool=(10.0, 2800, 12, "netherite"), dmg=(9.0, 6.0, 11.0, 6.5), armour=(4, 9, 7, 4, 4, 0.15, 45), light=5,
                    places=[(9, 5, "trapezoid", 4, 60, 0.0, "#minecraft:is_nether")],
                    ench={"sword": {"sharpness": 1}}, block_hard=12),
    "astral": dict(ru=("Звёздная руда", "Звёздный кристалл", "звёздного кристалла", "Звёздный"), en="Astral", gem=True, base="end", tier="diamond",
                   tool=(12.0, 2600, 20, "netherite"), dmg=(8.5, 6.0, 10.0, 6.0), armour=(4, 9, 7, 4, 3.5, 0.05, 42), light=7,
                   places=[(7, 4, "uniform", 4, 76, 0.0, "#minecraft:is_end")],
                   ench={"sword": {"sharpness": 2}, "pickaxe": {"fortune": 2}}, block_hard=8),
}
TOOLS = ["sword", "pickaxe", "axe", "shovel", "hoe"]
ARMOUR = ["helmet", "chestplate", "leggings", "boots"]
SPEEDS = {"sword": -2.4, "pickaxe": -2.8, "axe": -3.0, "shovel": -3.0, "hoe": 0.0}
SLOT = {"helmet": "head", "chestplate": "chest", "leggings": "legs", "boots": "feet"}
USES = {"helmet": 11, "chestplate": 16, "leggings": 15, "boots": 13}
RU_TOOL = {"sword": ("меч", 0), "pickaxe": ("кирка", 1), "axe": ("топор", 0), "shovel": ("лопата", 1), "hoe": ("мотыга", 1),
           "helmet": ("шлем", 0), "chestplate": ("нагрудник", 0), "leggings": ("поножи", 2), "boots": ("ботинки", 2)}
EN_TOOL = {"sword": "Sword", "pickaxe": "Pickaxe", "axe": "Axe", "shovel": "Shovel", "hoe": "Hoe",
           "helmet": "Helmet", "chestplate": "Chestplate", "leggings": "Leggings", "boots": "Boots"}
PATTERNS = {"sword": ["X", "X", "#"], "pickaxe": ["XXX", " # ", " # "], "axe": ["XX", "X#", " #"], "shovel": ["X", "#", "#"], "hoe": ["XX", " #", " #"],
            "helmet": ["XXX", "X X"], "chestplate": ["X X", "XXX", "XXX"], "leggings": ["XXX", "X X", "X X"], "boots": ["X X", "X X"]}
# Ores whose picture shimmers, and how the heavy blades are held: a fifth larger than other swords.
SHIMMER = ("ruby", "mythril", "adamant", "astral")
HEAVY = {"thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 5.5, 1], "scale": [1.08, 1.08, 1.08]}, "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 5.5, 1], "scale": [1.08, 1.08, 1.08]},
         "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.9, 1.13], "scale": [0.82, 0.82, 0.82]}, "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.9, 1.13], "scale": [0.82, 0.82, 0.82]}}
# What a full suit gives (effect, level), kept up by function/armour.
SUITS = {
    "amber": ("Удача в добыче и рыбалке", "Luck in loot and fishing", [("luck", 1)]),
    "silver": ("Видно в темноте", "See in the dark", [("night_vision", 0)]),
    "cobalt": ("Копаешь быстрее", "Dig faster", [("haste", 1)]),
    "ruby": ("Огонь и лава не жгут", "Fire and lava do not burn", [("fire_resistance", 0)]),
    "sapphire": ("Дышишь и быстро плаваешь под водой", "Breathe and swim fast under water", [("water_breathing", 0), ("dolphins_grace", 0)]),
    "titanium": ("Меньше урона", "Take less damage", [("resistance", 0)]),
    "mythril": ("Быстрее бегаешь и выше прыгаешь", "Run faster and jump higher", [("speed", 1), ("jump_boost", 0)]),
    "adamant": ("Бьёшь сильнее", "Hit harder", [("strength", 1)]),
    "astral": ("Медленно падаешь и видишь в темноте", "Fall slowly and see in the dark", [("slow_falling", 0), ("night_vision", 0)]),
}


def material(name):
    return f"{name}_gem" if ORES[name]["gem"] else f"{name}_ingot"


def ore_blocks(name):
    o = ORES[name]
    return [f"{name}_ore", f"deepslate_{name}_ore"] if o["base"] == "overworld" else [f"{name}_ore"]


def ru_adj(adj, form):
    """Янтарный меч, янтарная кирка, янтарные поножи."""
    if form == 0:
        return adj
    return adj[:-2] + ("ая" if form == 1 else "ые")


def build(w, png, lang):
    """w(path, json) writes a file, png(path, picture) a texture, lang[code][key] = text."""
    ru, en = lang["ru_ru"], lang["en_us"]
    tab, pick, stone_t, iron_t, diamond_t = [], [], [], [], []
    ores_tag, gen = [], {}
    base_tex = {"overworld": "stone", "nether": "netherrack", "end": "end_stone"}
    for name, o in ORES.items():
        mat = material(name)
        mid = f"{ID}:{mat}"
        # the material itself
        png(f"item/{mat}", stones.material(name))
        rare = {"netherite": "rare", "diamond": "uncommon"}.get(o["tool"][3], "common")
        fire = {"minecraft:damage_resistant": {"types": "#minecraft:is_fire"}} if name in ("adamant", "ruby") else {}
        w(f"data/{ID}/horizon/item/{mat}.json", {"template": "minecraft:diamond" if o["gem"] else "minecraft:iron_ingot", "rarity": rare, **({"components": fire} if fire else {})})
        flat(w, mat)
        ru[f"item.{ID}.{mat}"], en[f"item.{ID}.{mat}"] = o["ru"][1], f"{o['en']}{'' if o['gem'] else ' Ingot'}" + (" Crystal" if name == "astral" else "")
        tab.append(mid)
        drop = mid
        if not o["gem"]:
            raw = f"raw_{name}"
            png(f"item/{raw}", stones.raw(name))
            w(f"data/{ID}/horizon/item/{raw}.json", {"template": "minecraft:raw_iron", "rarity": rare, **({"components": fire} if fire else {})})
            flat(w, raw)
            ru[f"item.{ID}.{raw}"], en[f"item.{ID}.{raw}"] = f"Необработанный кусок {o['ru'][2]}", f"Raw {o['en']}"
            drop = f"{ID}:{raw}"
            tab.append(drop)
        # ore blocks: the game's own stone with our ore drawn over it
        if name in SHIMMER:  # four pictures the game fades between
            strip = Image.new("RGBA", (32, 128))
            for i, g in enumerate((0.0, 0.5, 1.0, 0.5)):
                strip.paste(stones.ore(name, g), (0, i * 32))
            png(f"block/{name}_ore_overlay", strip)
            w(f"assets/{ID}/textures/block/{name}_ore_overlay.png.mcmeta", {"animation": {"frametime": 9, "interpolate": True}})
        else:
            png(f"block/{name}_ore_overlay", stones.ore(name))
        for b in ore_blocks(name):
            deep = b.startswith("deepslate_")
            stone = "deepslate" if deep else base_tex[o["base"]]
            tpl = ("deepslate_" if deep else "") + ("diamond_ore" if o["gem"] else "iron_ore")
            hard = {"overworld": 4.5 if deep else 3.0, "nether": 6.0, "end": 5.0}[o["base"]]
            props = {"hardness": hard}
            if o["light"]:
                props["light"] = o["light"]
            if o["base"] == "nether":
                props["sounds"] = "minecraft:nether_gold_ore"
            w(f"data/{ID}/horizon/block/{b}.json", {"template": f"minecraft:{tpl}", "properties": props, "item": True})
            w(f"assets/{ID}/blockstates/{b}.json", {"variants": {"": {"model": f"{ID}:block/{b}"}}})
            end = f"minecraft:block/{stone}" + ("_top" if deep else "")
            w(f"assets/{ID}/models/block/{b}.json", {"parent": f"{ID}:block/ore", "textures": {"side": f"minecraft:block/{stone}", "end": end, "ore": f"{ID}:block/{name}_ore_overlay", "particle": f"minecraft:block/{stone}"}})
            w(f"assets/{ID}/items/{b}.json", {"model": {"type": "minecraft:model", "model": f"{ID}:block/{b}"}})
            ru[f"block.{ID}.{b}"] = o["ru"][0] + (" в глубинном сланце" if deep else "")
            en[f"block.{ID}.{b}"] = ("Deepslate " if deep else "") + f"{o['en']} Ore"
            w(f"data/{ID}/loot_table/blocks/{b}.json", {"type": "minecraft:block", "pools": [{"entries": [{"type": "minecraft:alternatives", "children": [
                {"type": "minecraft:item", "condition": "minecraft:tool/can_silk_touch", "name": f"{ID}:{b}"},
                {"type": "minecraft:item", "modifier": [{"type": "minecraft:apply_bonus", "enchantment": "minecraft:fortune", "formula": "minecraft:ore_drops"}, {"type": "minecraft:explosion_decay"}], "name": drop}]}], "rolls": 1}],
                "random_sequence": f"{ID}:blocks/{b}"})
            tab.append(f"{ID}:{b}"); pick.append(f"{ID}:{b}"); ores_tag.append(f"{ID}:{b}")
            {"stone": stone_t, "iron": iron_t, "diamond": diamond_t}[o["tier"]].append(f"{ID}:{b}")
        # storage block
        blk = f"{name}_block"
        png(f"block/{blk}", stones.block(name))
        props = {"hardness": o["block_hard"], **({"light": o["light"]} if o["light"] else {})}
        w(f"data/{ID}/horizon/block/{blk}.json", {"template": "minecraft:diamond_block" if o["gem"] else "minecraft:iron_block", "properties": props, "item": True})
        w(f"assets/{ID}/blockstates/{blk}.json", {"variants": {"": {"model": f"{ID}:block/{blk}"}}})
        w(f"assets/{ID}/models/block/{blk}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{ID}:block/{blk}"}})
        w(f"assets/{ID}/items/{blk}.json", {"model": {"type": "minecraft:model", "model": f"{ID}:block/{blk}"}})
        ru[f"block.{ID}.{blk}"], en[f"block.{ID}.{blk}"] = f"Блок {o['ru'][2]}", f"Block of {o['en']}"
        w(f"data/{ID}/loot_table/blocks/{blk}.json", {"type": "minecraft:block", "pools": [{"condition": {"type": "minecraft:survives_explosion"}, "entries": [{"type": "minecraft:item", "name": f"{ID}:{blk}"}], "rolls": 1}], "random_sequence": f"{ID}:blocks/{blk}"})
        tab.append(f"{ID}:{blk}"); pick.append(f"{ID}:{blk}")
        {"stone": stone_t, "iron": iron_t, "diamond": diamond_t}[o["tier"]].append(f"{ID}:{blk}")
        shaped(w, blk, "building", ["XXX", "XXX", "XXX"], {"X": mid}, f"{ID}:{blk}")
        w(f"data/{ID}/recipe/{mat}_from_block.json", {"type": "minecraft:crafting_shapeless", "category": "misc", "ingredients": [f"{ID}:{blk}"], "result": {"id": mid, "count": 9}})
        # smelting
        xp = {"stone": 0.7, "iron": 1.0, "diamond": 2.0}[o["tier"]]
        for src in ([drop] if not o["gem"] else []) + [f"{ID}:{b}" for b in ore_blocks(name)]:
            short = src.split(":")[1]
            for kind, t in (("smelting", 200), ("blasting", 100)):
                w(f"data/{ID}/recipe/{mat}_from_{kind}_{short}.json", {"type": f"minecraft:{kind}", "category": "misc", "group": mat, "cookingtime": t, "experience": xp, "ingredient": src, "result": {"id": mid}})
        # tools
        speed, uses, ench, tier = o["tool"]
        incorrect = {"iron": "iron", "diamond": "diamond", "netherite": "netherite"}[tier]
        for i, t in enumerate(TOOLS):
            it = f"{name}_{t}"
            dmg = o["dmg"][i] if i < 4 else 0.0
            sp = SPEEDS[t] + (0.4 if name == "mythril" and t != "hoe" else 0.0)
            comp = {"minecraft:max_damage": uses, "minecraft:enchantable": {"value": ench}, "minecraft:repairable": {"items": mid},
                    "minecraft:attribute_modifiers": [
                        {"type": "minecraft:attack_damage", "id": "minecraft:base_attack_damage", "amount": dmg, "operation": "add_value", "slot": "mainhand"},
                        {"type": "minecraft:attack_speed", "id": "minecraft:base_attack_speed", "amount": round(sp, 2), "operation": "add_value", "slot": "mainhand"}]}
            if t != "sword":
                comp["minecraft:tool"] = {"rules": [{"blocks": f"#minecraft:incorrect_for_{incorrect}_tool", "correct_for_drops": False}, {"blocks": f"#minecraft:mineable/{t}", "correct_for_drops": True, "speed": speed}]}
            if t in o["ench"]:
                comp["minecraft:enchantments"] = {f"minecraft:{k}": v for k, v in o["ench"][t].items()}
                comp["minecraft:enchantment_glint_override"] = False
            comp.update(fire)
            w(f"data/{ID}/horizon/item/{it}.json", {"template": f"minecraft:diamond_{t}", "rarity": rare, "components": comp})
            png(f"item/{it}", gear.KINDS[t](name))
            flat(w, it, "handheld", HEAVY if t == "sword" and name in ("amber", "cobalt", "titanium", "adamant") else None)
            shaped(w, it, "equipment", PATTERNS[t], {"X": mid, "#": "minecraft:stick"}, f"{ID}:{it}")
            tab.append(f"{ID}:{it}")
        # armour
        a = o["armour"]
        for i, t in enumerate(ARMOUR):
            it = f"{name}_{t}"
            mid_a = f"minecraft:armor.{t}"
            mods = [{"type": "minecraft:armor", "id": mid_a, "amount": float(a[i]), "operation": "add_value", "slot": SLOT[t]}]
            if a[4]:
                mods.append({"type": "minecraft:armor_toughness", "id": mid_a, "amount": float(a[4]), "operation": "add_value", "slot": SLOT[t]})
            if a[5]:
                mods.append({"type": "minecraft:knockback_resistance", "id": mid_a, "amount": a[5], "operation": "add_value", "slot": SLOT[t]})
            lore = [{"translate": f"{ID}.suit", "color": "gray", "italic": False}, {"translate": f"{ID}.suit.{name}", "color": "aqua", "italic": False}]
            comp = {"minecraft:max_damage": USES[t] * a[6], "minecraft:enchantable": {"value": ench}, "minecraft:repairable": {"items": mid}, "minecraft:attribute_modifiers": mods,
                    "minecraft:equippable": {"slot": SLOT[t], "asset_id": f"{ID}:{name}", "equip_sound": "minecraft:item.armor.equip_diamond" if o["gem"] else "minecraft:item.armor.equip_iron"},
                    "minecraft:lore": lore, **fire}
            png(f"item/{it}", armour.icon(name, t))
            flat(w, it)
            if t == "helmet":  # worn, it is a model of its own; the flat picture stays for the bag and the hand
                m = armour.helmet(name)
                png(f"item/worn/{it}", m.image)
                w(f"assets/{ID}/models/item/worn/{it}.json", m.json(f"{ID}:item/worn/{it}", {"head": {"scale": [1.6, 1.6, 1.6]}}))
                del comp["minecraft:equippable"]["asset_id"]
                w(f"assets/{ID}/items/{it}.json", {"model": {"type": "minecraft:select", "property": "minecraft:display_context", "cases": [{"when": "head", "model": {"type": "minecraft:model", "model": f"{ID}:item/worn/{it}"}}],
                                                             "fallback": {"type": "minecraft:model", "model": f"{ID}:item/{it}"}}}, again=True)
            w(f"data/{ID}/horizon/item/{it}.json", {"template": f"minecraft:diamond_{t}", "rarity": rare, "components": comp})
            shaped(w, it, "equipment", PATTERNS[t], {"X": mid}, f"{ID}:{it}")
            tab.append(f"{ID}:{it}")
        for t in TOOLS + ARMOUR:
            word, form = RU_TOOL[t]
            ru[f"item.{ID}.{name}_{t}"], en[f"item.{ID}.{name}_{t}"] = f"{ru_adj(o['ru'][3], form)} {word}", f"{o['en']} {EN_TOOL[t]}"
        layer = [{"texture": f"{ID}:{name}"}]
        w(f"assets/{ID}/equipment/{name}.json", {"layers": {"humanoid": layer, "humanoid_baby": layer, "humanoid_leggings": layer}})
        body, legs = armour.worn(name)
        png(f"entity/equipment/humanoid/{name}", body); png(f"entity/equipment/humanoid_baby/{name}", body); png(f"entity/equipment/humanoid_leggings/{name}", legs)
        ru[f"{ID}.suit.{name}"], en[f"{ID}.suit.{name}"] = SUITS[name][0], SUITS[name][1]
        # in the ground
        for i, (count, size, shape, lo, hi, hidden, biomes) in enumerate(o["places"]):
            f = f"ore_{name}" + (f"_{i + 1}" if i else "")
            if o["base"] == "overworld":
                targets = [(f"{ID}:{name}_ore", rule("stone_ore_replaceables", 0, 2031)), (f"{ID}:deepslate_{name}_ore", rule("deepslate_ore_replaceables", -2032, 8))]
            elif o["base"] == "nether":
                targets = [(f"{ID}:{name}_ore", {"predicate_type": "minecraft:tag_match", "tag": "minecraft:base_stone_nether"})]
            else:
                targets = [(f"{ID}:{name}_ore", {"predicate_type": "minecraft:block_match", "block": "minecraft:end_stone"})]
            w(f"data/{ID}/worldgen/feature/{f}.json", {"type": "minecraft:ore", "discard_chance_on_air_exposure": hidden, "size": size, "targets": [{"state": s, "target": t} for s, t in targets]})
            w(f"data/{ID}/worldgen/placed_feature/{f}.json", {"feature": f"{ID}:{f}", "placement": [{"type": "minecraft:count", "count": count}, {"type": "minecraft:in_square"},
                {"type": "minecraft:height_range", "height": {"type": f"minecraft:{shape}", "min_inclusive": {"absolute": lo}, "max_inclusive": {"absolute": hi}}}, {"type": "minecraft:biome"}]})
            gen.setdefault(biomes, []).append(f"{ID}:{f}")
    for biomes, feats in gen.items():
        short = biomes.split(":")[1].replace("is_", "")
        w(f"data/{ID}/neoforge/biome_modifier/ores_{short}.json", {"type": "neoforge:add_features", "biomes": biomes, "features": feats, "step": "underground_ores" if short != "end" else "underground_ores"})
    # the shared ore model: a stone cube with the ore drawn on the same faces
    def cube(tex):
        return {"from": [0, 0, 0], "to": [16, 16, 16], "faces": {f: {"uv": [0, 0, 16, 16], "texture": tex if isinstance(tex, str) else tex[f], "cullface": f} for f in ("down", "up", "north", "south", "west", "east")}}
    sides = {f: "#end" if f in ("up", "down") else "#side" for f in ("down", "up", "north", "south", "west", "east")}
    w(f"assets/{ID}/models/block/ore.json", {"parent": "minecraft:block/block", "elements": [cube(sides), cube("#ore")]})
    tag = lambda p, v: w(f"data/{p}.json", {"values": v})
    tag("minecraft/tags/block/mineable/pickaxe", pick)
    for t, v in (("stone", stone_t), ("iron", iron_t), ("diamond", diamond_t)):
        tag(f"minecraft/tags/block/needs_{t}_tool", v)
    tag("c/tags/block/ores", ores_tag)
    # The kinds of tools and armour in the game's own tags: enchanting, trims, sweeping and so on.
    for t in TOOLS:
        tag(f"minecraft/tags/item/{t}s", [f"{ID}:{n}_{t}" for n in ORES])
    for t, g in (("helmet", "head_armor"), ("chestplate", "chest_armor"), ("leggings", "leg_armor"), ("boots", "foot_armor")):
        tag(f"minecraft/tags/item/{g}", [f"{ID}:{n}_{t}" for n in ORES])
    ru[f"{ID}.suit"], en[f"{ID}.suit"] = "Полный комплект:", "Full suit:"
    return tab, ores_tag


def rule(tag, lo, hi):
    """The game's own rule for ore in stone or deepslate, with tuff taking the kind of its height."""
    special = {"predicate_type": "minecraft:tag_match", "tag": "minecraft:height_specific_ore_replaceables"}
    return {"predicate_type": "minecraft:any_of", "rules": [
        {"predicate_type": "minecraft:all_of", "rules": [special, {"predicate_type": "minecraft:height_match", "min_inclusive": lo, "max_inclusive": hi}]},
        {"predicate_type": "minecraft:all_of", "rules": [{"predicate_type": "minecraft:not", "rule": special}, {"predicate_type": "minecraft:tag_match", "tag": f"minecraft:{tag}"}]}]}


def flat(w, item, parent="generated", display=None):
    w(f"assets/{ID}/items/{item}.json", {"model": {"type": "minecraft:model", "model": f"{ID}:item/{item}"}})
    w(f"assets/{ID}/models/item/{item}.json", {"parent": f"minecraft:item/{parent}", "textures": {"layer0": f"{ID}:item/{item}"}, **({"display": display} if display else {})})


def shaped(w, name, category, pattern, key, result, count=1):
    w(f"data/{ID}/recipe/{name}.json", {"type": "minecraft:crafting_shaped", "category": category, "pattern": pattern, "key": key, "result": {"id": result, "count": count}})
