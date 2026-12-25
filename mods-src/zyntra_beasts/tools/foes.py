"""Those who hunt the player: five hostile mobs and five bosses. What they are, how they fight and what they drop; how a
boss sleeps in its hall, wakes, rages and comes back. Their bodies are in foebodies.py, their halls in halls.py.

A foe is a zombie of the game with its own numbers and sounds that nobody can see, and a display with our model moved to it
(beasts.py, "the body that is seen"). Scores of its own: zb.cd is the time of the next trick, zb.job the trick it is doing,
zb.step the beat of it (five ticks each), zb.pose a frame it holds, zb.phase 2 below half of a boss's health, zb.den ties a
boss to its lair, a marker in the middle of its hall."""
import math

import numpy as np

import foebodies as fb
from draw import Canvas, poly, ramp

ID = "zyntra_beasts"
FIRST = 9  # kinds 1 to 8 are the pets
G = "gamemode=!creative,gamemode=!spectator"
AIR = "#minecraft:air"
SOFT = "#minecraft:replaceable"
REST = 24000  # a slain boss is back in its hall after twenty minutes

# tall: how high the body stands, in blocks; box: how much bigger than a zombie what can be hit is.
FOE = {
    "shardling": dict(ru="Осколыш", en="Shardling", tall=1.2, box=.72, hp=16, dmg=3.5, speed=.31, armor=4, weight=24, group=(1, 3),
                      home=["#minecraft:is_overworld"], halls=["minecraft:deep_dark"],
                      sounds=dict(ambient="block.amethyst_block.chime", hurt="block.amethyst_block.hit", death="block.amethyst_cluster.break", step="entity.spider.step"),
                      drops=[("minecraft:amethyst_shard", 0, 2, 1), ("zb:sapphire_gem", 1, 1, .05), ("zb:amber_gem", 1, 1, .08)]),
    "cinderling": dict(ru="Зольник", en="Cinderling", tall=2.2, box=1.0, hp=22, dmg=4, speed=.25, armor=2, weight=34, group=(1, 2),
                       home=["minecraft:desert", "#minecraft:is_badlands", "#minecraft:is_savanna", "minecraft:nether_wastes", "minecraft:basalt_deltas"],
                       sounds=dict(ambient="entity.blaze.ambient", hurt="entity.blaze.hurt", death="entity.blaze.death", step="none"),
                       drops=[("minecraft:coal", 0, 2, 1), ("minecraft:blaze_powder", 1, 1, .35), ("zb:ruby_gem", 1, 1, .05)]),
    "rimeguard": dict(ru="Стылый страж", en="Rimeguard", tall=2.45, box=1.1, hp=34, dmg=6, speed=.23, armor=10, weight=34, group=(1, 2),
                      home=["minecraft:snowy_plains", "minecraft:ice_spikes", "minecraft:snowy_taiga", "minecraft:grove", "minecraft:snowy_slopes", "minecraft:frozen_peaks", "minecraft:jagged_peaks"],
                      sounds=dict(ambient="entity.stray.ambient", hurt="entity.stray.hurt", death="entity.stray.death", step="entity.stray.step"),
                      drops=[("minecraft:ice", 0, 2, 1), ("minecraft:iron_ingot", 1, 2, .4), ("zb:silver_ingot", 1, 1, .12), ("zb:cobalt_ingot", 1, 1, .05)]),
    "rotling": dict(ru="Гниляк", en="Rotling", tall=1.75, box=.9, hp=28, dmg=5, speed=.22, armor=3, weight=34, group=(1, 2),
                    home=["minecraft:swamp", "minecraft:mangrove_swamp", "minecraft:dark_forest", "minecraft:pale_garden", "minecraft:old_growth_pine_taiga", "minecraft:old_growth_spruce_taiga", "#minecraft:is_jungle"],
                    sounds=dict(ambient="entity.creaking.ambient", hurt="entity.bogged.hurt", death="entity.bogged.death", step="block.mangrove_roots.step"),
                    drops=[("minecraft:red_mushroom", 0, 2, 1), ("minecraft:slime_ball", 1, 2, .4), ("zb:amber_gem", 1, 1, .12)]),
    "voltwisp": dict(ru="Искровик", en="Voltwisp", tall=1.9, box=.95, hp=20, dmg=4, speed=.28, armor=4, weight=16, group=(1, 1),
                     home=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:meadow", "minecraft:windswept_hills", "minecraft:windswept_gravelly_hills", "minecraft:windswept_forest", "minecraft:savanna_plateau", "minecraft:stony_peaks"],
                     sounds=dict(ambient="entity.breeze.idle_ground", hurt="entity.breeze.hurt", death="entity.breeze.death", step="none"),
                     drops=[("minecraft:copper_ingot", 0, 3, 1), ("minecraft:glowstone_dust", 1, 3, .5), ("zb:titanium_ingot", 1, 1, .05)]),
    "gromm": dict(ru="Громм", en="Gromm", title=("каменный титан", "the Stone Titan"), color="#4fe8d4", bar="blue", tall=6.0, box=2.5, hp=320, dmg=11, speed=.21, armor=10,
                  sounds=dict(ambient="entity.warden.ambient", hurt="entity.iron_golem.hurt", death="entity.iron_golem.death", step="entity.ravager.step"),
                  drops=[("zb:heart_gromm", 1, 1, 1), ("zb:stonemaw_spawn_egg", 1, 1, 1), ("zb:mythril_ingot", 2, 4, 1), ("zb:titanium_ingot", 2, 5, 1), ("minecraft:diamond", 1, 3, 1)], guards="shardling"),
    "ignar": dict(ru="Игнар", en="Ignar", title=("пепельный владыка", "the Lord of Ash"), color="#ff8a2a", bar="red", tall=5.0, box=2.2, hp=280, dmg=10, speed=.27, armor=8,
                  sounds=dict(ambient="entity.ravager.ambient", hurt="entity.ravager.hurt", death="entity.ravager.death", step="entity.ravager.step"),
                  drops=[("zb:heart_ignar", 1, 1, 1), ("zb:firemane_spawn_egg", 1, 1, 1), ("zb:ruby_gem", 3, 6, 1), ("zb:adamant_ingot", 1, 2, 1), ("minecraft:blaze_rod", 2, 5, 1)], guards="cinderling"),
    "krista": dict(ru="Криста", en="Krista", title=("ледяная королева", "the Ice Queen"), color="#8fe0ff", bar="white", tall=4.6, box=1.9, hp=260, dmg=8, speed=.25, armor=6,
                   sounds=dict(ambient="entity.evoker.ambient", hurt="entity.evoker.hurt", death="entity.evoker.death", step="none"),
                   drops=[("zb:heart_krista", 1, 1, 1), ("zb:frostfang_spawn_egg", 1, 1, 1), ("zb:sapphire_gem", 3, 6, 1), ("zb:silver_ingot", 4, 8, 1), ("minecraft:diamond", 1, 3, 1)], guards="rimeguard"),
    "rotroot": dict(ru="Гнилокорень", en="Rotroot", title=("сердце гиблой рощи", "Heart of the Dead Grove"), color="#8dff4a", bar="green", tall=6.4, box=2.7, hp=340, dmg=10, speed=.19, armor=6,
                    sounds=dict(ambient="entity.creaking.ambient", hurt="entity.creaking.sway", death="entity.creaking.death", step="block.mangrove_roots.step"),
                    drops=[("zb:heart_rotroot", 1, 1, 1), ("zb:woodward_spawn_egg", 1, 1, 1), ("zb:amber_gem", 5, 9, 1), ("minecraft:emerald", 3, 8, 1), ("zb:cobalt_ingot", 3, 6, 1)], guards="rotling"),
    "voltar": dict(ru="Вольтар", en="Voltar", title=("грозовой змей", "the Storm Serpent"), color="#ffe04a", bar="yellow", tall=0, scale=3.3, box=2.0, hp=240, dmg=9, speed=.25, armor=6,
                   sounds=dict(ambient="entity.phantom.ambient", hurt="entity.ender_dragon.hurt", death="entity.phantom.death", step="none"),
                   drops=[("zb:heart_voltar", 1, 1, 1), ("zb:stormwing_spawn_egg", 1, 1, 1), ("zb:astral_gem", 2, 4, 1), ("zb:titanium_ingot", 3, 6, 1), ("minecraft:lightning_rod", 1, 2, 1)], guards="voltwisp"),
}
NAMES = list(FOE)
KIND = {n: FIRST + i for i, n in enumerate(NAMES)}
MOBS, BOSSES = NAMES[:5], NAMES[5:]
SCORES = "step pose phase den".split()

TROPHY = {  # what each boss leaves: name and what is said of it
    "gromm": (("Сердце горы", "Heart of the Mountain"), ("Камень, который ещё бьётся", "A stone that still beats")),
    "ignar": (("Уголь владыки", "Ember of the Lord"), ("Не гаснет даже под водой", "It does not go out even under water")),
    "krista": (("Осколок короны", "Shard of the Crown"), ("Холод, который помнит трон", "A cold that remembers the throne")),
    "rotroot": (("Живой корень", "Living Root"), ("Тянется к теплу руки", "It reaches for a warm hand")),
    "voltar": (("Око бури", "Eye of the Storm"), ("Внутри всё ещё гремит", "It still thunders inside")),
}

TEAL = "minecraft:dust{color:[0.17,0.85,0.81],scale:1.7}"
SPARK = "minecraft:electric_spark"
SNOW = "minecraft:snowflake"
FLAME = "minecraft:flame"
SPORE = "minecraft:dust{color:[0.45,0.9,0.16],scale:1.7}"
VIOLET = "minecraft:dust{color:[0.68,0.3,0.95],scale:1.2}"


# ------------------------------------------------------------------ small words the tricks are made of
def ring(r, particle, y=.15, n=None, spread="0 0 0 0 1"):
    n = n or max(8, round(r * 4.2))
    return [f"particle {particle} ~{r * math.cos(2 * math.pi * k / n):.2f} ~{y} ~{r * math.sin(2 * math.pi * k / n):.2f} {spread}" for k in range(n)]


def strike(r, dmg, kind="mob_attack", place="", more=""):
    """Hurts every player within r, and pets a little less."""
    at = f"positioned {place} " if place else ""
    return [f"execute {at}as @a[distance={r if '..' in str(r) else f'..{r}'},{G}{more}] run damage @s {dmg} minecraft:{kind} by @n[tag=zb.now]",
            f"execute {at}as @e[tag=zb.pet,distance={r if '..' in str(r) else f'..{r}'}] run damage @s {dmg * .5:.1f} minecraft:{kind} by @n[tag=zb.now]"]


def sound(name, volume=1.5, pitch=1.0, r=40, who="hostile"):
    return f"playsound minecraft:{name} {who} @a[distance=..{r}] ~ ~ ~ {volume} {pitch}"


def pose(n):
    return [f"scoreboard players set @s zb.pose {n}", "function zb:foe/hold"]


STOP = "data modify entity @s NoAI set value 1b"
FREE = "data modify entity @s NoAI set value 0b"
FACE = f"execute facing entity @p[distance=..48,{G}] feet run tp @s ~ ~ ~ ~ 0"
OVER = "function zb:boss/over"


def fx(name, place="~ ~ ~", scale=1.0, life=14, turn=0, tags=""):
    """Something of ours that shoots out of the ground, stands a moment and sinks back."""
    return (f'summon minecraft:item_display {place} {{Tags:["zb.fx","zb.new_fx"{tags}],Rotation:[{turn}f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{{sky:15,block:12}},'
            f'transformation:{{translation:[0f,{-scale * 1.2:.2f}f,0f],scale:[{scale}f,{scale}f,{scale}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}},item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"zb:fx/{name}"}}}}}}'
            f"\nscoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait {life}\nscoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step {round(scale * 1000)}\ntag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx")


def shot(name, scale=1.0, life=50, down=False):
    """A missile of ours: summoned where it starts, already turned to where it flies."""
    return (f'summon minecraft:item_display ~ ~ ~ {{Tags:["zb.shot","zb.s_{name}","zb.new_shot"],teleport_duration:1,view_range:1.2f,item_display:"none",brightness:{{sky:15,block:15}},'
            f'transformation:{{translation:[0f,0f,0f],scale:[{scale}f,{scale}f,{scale}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}},item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"zb:fx/{name}"}}}}}}'
            f"\ntp @e[type=minecraft:item_display,tag=zb.new_shot] ~ ~ ~ ~ ~\nscoreboard players set @e[type=minecraft:item_display,tag=zb.new_shot] zb.wait {life}\ntag @e[type=minecraft:item_display,tag=zb.new_shot] remove zb.new_shot")


def functions(f, t):
    """Adds the functions of the foes to those of the beasts; t makes a translated text."""
    BODY = "type=minecraft:item_display,tag=zb.body"
    title = lambda n: "{" + f'translate:"{ID}.boss.{n}",color:"{FOE[n]["color"]}"' + "}"

    # ---- the frame of it: called from the beats in beasts.py
    f["foe/ticks"] = "\n".join(f"execute as @e[type=zb:{n},tag=zb.dressed] at @s run function zb:body/tick_{KIND[n]}" for n in MOBS)
    f["boss/ticks"] = "\n".join([f"execute as @e[type=zb:{n},tag=zb.dressed] at @s run function zb:body/tick_{KIND[n]}" for n in BOSSES] + ["execute as @e[type=zb:voltar,tag=zb.dressed,tag=!zb.sleep] at @s run function zb:boss/voltar/fly"])
    f["foe/newcomers"] = "\n".join(f"execute as @e[type=zb:{n},tag=!zb.dressed,tag=!zb.gone] at @s run function zb:body/dress" for n in NAMES)
    f["foe/dress"] = "\n".join([
        "# the zombie in it neither picks things up, nor is a child, nor burns by day, nor turns into a drowned one",
        "tag @s add zb.fiend", "data merge entity @s {CanPickUpLoot:0b,IsBaby:0b,CanBreakDoors:0b}",
        'data modify entity @s equipment set value {head:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zb:none"}}}', "data modify entity @s drop_chances set value {head:0.0f}",
        "scoreboard players set @s zb.pose 0", "scoreboard players set @s zb.job 0", "scoreboard players set @s zb.step 0", "scoreboard players set @s zb.phase 1", "scoreboard players set @s zb.si 0", "scoreboard players operation @s zb.cd = #now zb.t", "scoreboard players add @s zb.cd 40",
        f"execute if score @s zb.kind matches {KIND['gromm']}.. run function zb:boss/dress",
        f"execute if entity @s[type=zb:cinderling] run effect give @s minecraft:fire_resistance infinite 0 true", f"execute if entity @s[type=zb:ignar] run effect give @s minecraft:fire_resistance infinite 0 true"])
    # Осколыши live in the depths: one that the night brings to the surface is taken away before anybody sees it
    # (the game puts them further than 20 blocks from everybody; a nearer one came out of an egg).
    f["foe/shallow"] = """
execute if entity @s[tag=zb.warder] run return fail
execute if entity @a[distance=..20,limit=1] run return fail
execute unless predicate {type:"minecraft:location_check",predicate:{dimension:"minecraft:overworld"}} run return fail
execute positioned over world_surface if entity @s[distance=..9] run return 1
return fail
"""
    f["foe/away"] = """
tag @s add zb.gone
data merge entity @s {Silent:1b,NoAI:1b,DeathLootTable:"minecraft:empty"}
tp @s ~ -350 ~
"""
    # ---- how it holds itself
    f["foe/look"] = f"""
execute unless entity @a[distance=..48,limit=1] run return 0
scoreboard players set #hurt zb.t 0
execute store result score #h zb.t run data get entity @s HurtTime
execute if score #h zb.t matches 1.. run scoreboard players set #hurt zb.t 1
scoreboard players operation #f zb.t = @s zb.pose
execute if score #f zb.t matches 0 if entity @s[tag=!zb.boss] if entity @a[distance=..2.7,{G},limit=1] run function zb:foe/blow
execute if score #f zb.t matches 0 if entity @s[tag=zb.boss] if entity @a[distance=..4.6,{G},limit=1] run function zb:foe/blow
function zb:foe/show
"""
    f["foe/show"] = f"""
scoreboard players set #pose zb.t 0
execute if score #f zb.t matches 1.. run scoreboard players set #pose zb.t 2
execute if score #pose zb.t matches 0 if score #hurt zb.t matches 0 if entity @s[tag=!zb.busy] run return 0
tag @s remove zb.busy
execute if score #pose zb.t matches 2 run tag @s add zb.busy
execute if score #hurt zb.t matches 1 run tag @s add zb.busy
scoreboard players operation #id zb.t = @s zb.id
execute as @e[{BODY},distance=..9] if score @s zb.id = #id zb.t run function zb:body/hold
"""
    f["foe/blow"] = f"""
# a blow takes a second: the arm goes up, comes down and rests
execute if score #blow zb.t matches ..1 run scoreboard players set #f zb.t {fb.RAISE}
execute if score #blow zb.t matches 2 run scoreboard players set #f zb.t {fb.HIT}
execute if score #blow zb.t matches 3.. run scoreboard players set #f zb.t {fb.HIT + 1}
"""
    f["foe/hold"] = """
# takes up its pose at once, whoever looks
scoreboard players set #hurt zb.t 0
scoreboard players operation #f zb.t = @s zb.pose
function zb:foe/show
"""
    # ---- the tricks of the five mobs
    f["foe/think"] = "\n".join(["execute if entity @s[tag=zb.ice] run return 0", f"execute if entity @a[distance=..26,limit=1] run function zb:foe/air", "execute if score @s zb.job matches 0 if score @s zb.cd > #now zb.t run return 0", f"execute unless entity @a[distance=..16,{G},limit=1] run return run function zb:foe/calm"]
                                + [f"execute if score @s zb.kind matches {KIND[n]} run return run function zb:foe/{n}" for n in MOBS])
    f["foe/air"] = "\n".join(f"execute if score @s zb.kind matches {KIND[n]} run return run particle {p}" for n, p in (
        ("shardling", f"{VIOLET} ~ ~.6 ~ .4 .3 .4 0 2"), ("cinderling", f"{FLAME} ~ ~.5 ~ .2 .3 .2 .01 3"), ("rimeguard", f"{SNOW} ~ ~1.2 ~ .4 .6 .4 .01 3"), ("rotling", f"{SPORE} ~ ~1.2 ~ .6 .3 .6 0 2"), ("voltwisp", f"{SPARK} ~ ~1.1 ~ .5 .5 .5 .1 4")))
    f["foe/calm"] = "execute if score @s zb.job matches 1.. run function zb:foe/done"
    f["foe/done"] = """
scoreboard players set @s zb.job 0
scoreboard players set @s zb.pose 0
function zb:foe/hold
"""
    wait = lambda n: ["scoreboard players operation @s zb.cd = #now zb.t", f"scoreboard players add @s zb.cd {n}"]
    leap = lambda along, up: [f"scoreboard players set #along zb.t {round(along * 1000)}", f"data modify storage zb:t vy set value {up}", "function zb:foe/leap"]
    f["foe/leap"] = f"""
# throws it at the player: the way there, a block long, is measured with a marker
execute facing entity @p[distance=..40,{G}] feet rotated ~ 0 positioned ^ ^ ^1 summon minecraft:marker run function zb:foe/leap_way
execute store result score #x0 zb.t run data get entity @s Pos[0] 1000
execute store result score #z0 zb.t run data get entity @s Pos[2] 1000
scoreboard players operation #x1 zb.t -= #x0 zb.t
scoreboard players operation #z1 zb.t -= #z0 zb.t
scoreboard players operation #x1 zb.t *= #along zb.t
scoreboard players operation #z1 zb.t *= #along zb.t
execute store result storage zb:t vx double 0.000001 run scoreboard players get #x1 zb.t
execute store result storage zb:t vz double 0.000001 run scoreboard players get #z1 zb.t
function zb:foe/leap_m with storage zb:t
"""
    f["foe/leap_way"] = """
execute store result score #x1 zb.t run data get entity @s Pos[0] 1000
execute store result score #z1 zb.t run data get entity @s Pos[2] 1000
kill @s
"""
    f["foe/leap_m"] = "$data modify entity @s Motion set value [$(vx)d,$(vy)d,$(vz)d]"
    f["foe/shardling"] = "\n".join([f"execute unless entity @a[distance=2.6..9,{G},limit=1] run return 0", "execute unless entity @s[nbt={OnGround:1b}] run return 0"] + wait(50) + leap(.85, .42) + [sound("block.amethyst_block.resonate", 1, 1.6, 16), f"particle {VIOLET} ~ ~.4 ~ .3 .2 .3 0 10"])
    f["foe/cinderling"] = "\n".join(["execute if score @s zb.job matches 1 run return run function zb:foe/cinderling_throw", "execute if score @s zb.job matches 2 run return run function zb:foe/done", f"execute unless entity @a[distance=3.4..16,{G},limit=1] run return 0", "scoreboard players set @s zb.job 1", FACE] + pose(fb.RAISE) + [sound("item.firecharge.use", .8, .8, 24)])
    f["foe/cinderling_throw"] = "\n".join(["scoreboard players set @s zb.job 2"] + wait(55) + pose(fb.HIT + 1) + [
        f"execute positioned ~ ~1.7 ~ facing entity @p[distance=..24,{G}] eyes rotated ~{a} ~ positioned ^ ^ ^.9 run function zb:shot/ember" for a in (-4, 5)] + [sound("entity.blaze.shoot", 1, 1.1, 24)])
    f["foe/rimeguard"] = "\n".join([f"execute if entity @a[distance=..3,{G},limit=1] run return run function zb:foe/rimeguard_cold", f"execute unless entity @a[distance=3..8,{G},limit=1] run return 0", "execute unless entity @s[nbt={OnGround:1b}] run return 0"] + wait(90)
                                   + leap(1.05, .22) + [sound("item.trident.riptide_1", .7, .8, 20), f"particle {SNOW} ~ ~.8 ~ .5 .6 .5 .05 24"])
    f["foe/rimeguard_cold"] = "\n".join(wait(30) + [f"execute as @a[distance=..3,{G}] run effect give @s minecraft:slowness 2 1", f"particle {SNOW} ~ ~1 ~ 1.2 .6 1.2 .03 18"])
    f["foe/rotling"] = "\n".join(["execute if score @s zb.job matches 1 run return run function zb:foe/rotling_puff", f"execute unless entity @a[distance=..4.5,{G},limit=1] run return 0", "scoreboard players set @s zb.job 1"] + pose(fb.RAISE) + [sound("block.fungus.break", 1.4, .6, 20)])
    f["foe/rotling_puff"] = "\n".join(wait(130) + ['summon minecraft:area_effect_cloud ~ ~.1 ~ {Radius:2.6f,Duration:70,WaitTime:4,RadiusPerTick:-0.012f,potion_contents:{potion:"minecraft:poison"}}', f"particle {SPORE} ~ ~1 ~ 1.4 .6 1.4 0 50", sound("entity.puffer_fish.blow_out", 1.2, .7, 20), "function zb:foe/done"])
    f["foe/voltwisp"] = "\n".join(["execute if score @s zb.job matches 1 run return run function zb:foe/voltwisp_arc", f"execute unless entity @a[distance=..10,{G},limit=1] run return 0", "scoreboard players set @s zb.job 1"] + pose(fb.RAISE) + [sound("block.trial_spawner.about_to_spawn_item", 1, 1.6, 20)])
    f["foe/voltwisp_arc"] = "\n".join(wait(70) + ["tag @s add zb.now", f"execute as @a[distance=..11,{G},sort=nearest,limit=1] at @s run function zb:foe/voltwisp_hit"]
                                      + [f"execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,{G}] eyes run particle {SPARK} ^{.35 * math.sin(d * 2.1):.2f} ^{.3 * math.cos(d * 2.7):.2f} ^{d} .05 .05 .05 .05 3" for d in (1, 1.8, 2.6, 3.4, 4.2, 5, 5.8, 6.6, 7.4)] + ["tag @s remove zb.now", sound("entity.lightning_bolt.impact", .5, 1.8, 24), "function zb:foe/done"])
    f["foe/voltwisp_hit"] = f"damage @s 5 minecraft:lightning_bolt by @n[tag=zb.now]\nparticle {SPARK} ~ ~1 ~ .3 .7 .3 .4 30"

    # ---- missiles
    f["shot/fly"] = "\n".join(["scoreboard players remove @s zb.wait 1", "execute if score @s zb.wait matches ..0 run return run kill @s"] + [f"execute if entity @s[tag=zb.s_{n}] run return run function zb:shot/{n}_fly" for n in ("ember", "icicle", "spark", "meteor")])

    def missile(name, speed, trail, reach, hit, scale, life=50, drop=0.0):
        f[f"shot/{name}"] = shot(name, scale, life)
        f[f"shot/{name}_fly"] = "\n".join([f"tp @s ^ ^{-drop} ^{speed}", f"particle {trail}", f"execute at @s positioned ~ ~-.9 ~ if entity @a[distance=..{reach},{G},limit=1] run return run execute at @s run function zb:shot/{name}_hit", f"execute at @s positioned ~ ~-.6 ~ if entity @e[tag=zb.pet,distance=..{reach},limit=1] run return run execute at @s run function zb:shot/{name}_hit", f"execute at @s unless block ~ ~ ~ {SOFT} run function zb:shot/{name}_hit"])
        f[f"shot/{name}_hit"] = "\n".join(["tag @n[tag=zb.fiend] add zb.now"] + hit + ["tag @e[tag=zb.now] remove zb.now", "kill @s"])

    burn = lambda r: f"execute as @a[distance=..{r},{G}] at @s run function zb:shot/ignite"
    f["shot/ignite"] = f"""
# fire on the ground would eat houses and woods, so a small ball of fire falls on the head instead
execute store result score #b zb.t run data get entity @s Fire
execute if score #b zb.t matches 1.. run return 0
execute if block ~ ~2.6 ~ {AIR} run summon minecraft:small_fireball ~ ~2.6 ~ {{Motion:[0.0d,-0.9d,0.0d]}}
"""
    missile("ember", .75, f"{FLAME} ~ ~ ~ .06 .06 .06 .01 2", 1.25, strike(1.5, 4, "mob_projectile", "~ ~-.9 ~") + [burn(2.2), f"particle minecraft:lava ~ ~ ~ .1 .1 .1 0 5", sound("entity.generic.extinguish_fire", .5, 1.4, 16)], .75)
    missile("icicle", .85, f"{SNOW} ~ ~ ~ .04 .04 .04 .01 2", 1.25, strike(1.5, 5, "mob_projectile", "~ ~-.9 ~") + [f"execute positioned ~ ~-.9 ~ as @a[distance=..1.8,{G}] run effect give @s minecraft:slowness 2 1", 'particle minecraft:block{block_state:"minecraft:blue_ice"} ~ ~ ~ .2 .2 .2 0 16', sound("block.glass.break", .8, 1.4, 16)], .9)
    missile("spark", .7, f"{SPARK} ~ ~ ~ .2 .2 .2 .05 3", 1.35, strike(2.2, 5, "lightning_bolt", "~ ~-.9 ~") + [f"particle {SPARK} ~ ~ ~ .6 .6 .6 .5 30", sound("entity.lightning_bolt.impact", .5, 1.7, 24)], 1.0)
    missile("meteor", .9, f"{FLAME} ~ ~ ~ .3 .3 .3 .03 6", 1.6, strike(3, 8, "fireball", "~ ~-.6 ~") + [burn(3), "particle minecraft:explosion ~ ~.4 ~ .8 .3 .8 0 5", "particle minecraft:lava ~ ~.2 ~ .8 .2 .8 0 14", sound("entity.generic.explode", 1.1, 1.2, 32)], 1.6)

    # ---- things that shoot out of the ground: up at once, then a stand, then down
    f["fx/all"] = "execute as @e[type=minecraft:item_display,tag=zb.fx] run function zb:fx/one"
    f["fx/one"] = """
scoreboard players remove @s zb.wait 1
execute if score @s zb.wait matches ..0 run return run kill @s
execute unless entity @s[tag=zb.up] run return run function zb:fx/up
execute if score @s zb.wait matches 2 run function zb:fx/down
"""
    f["fx/up"] = """
tag @s add zb.up
execute store result storage zb:t s double 0.001 run scoreboard players get @s zb.step
execute store result storage zb:t y double 0.0005 run scoreboard players get @s zb.step
function zb:fx/move with storage zb:t
"""
    f["fx/down"] = """
execute store result storage zb:t s double 0.001 run scoreboard players get @s zb.step
execute store result storage zb:t y double -0.0012 run scoreboard players get @s zb.step
function zb:fx/move with storage zb:t
"""
    f["fx/move"] = "$data merge entity @s {start_interpolation:0,transformation:{translation:[0f,$(y)f,0f],scale:[$(s)f,$(s)f,$(s)f]}}"

    # ================================================================ bosses
    by = lambda what: [f"execute if score @s zb.kind matches {KIND[n]} run return run function zb:boss/{n}/{what}" for n in BOSSES]
    f["boss/dress"] = "\n".join(["tag @s add zb.boss", "data modify entity @s PersistenceRequired set value 1b", "scoreboard players operation @s zb.wait = #now zb.t", "scoreboard players add @s zb.wait 200", "execute if entity @s[type=zb:voltar] run data merge entity @s {NoAI:1b,NoGravity:1b}", "execute if entity @s[type=zb:voltar] run tag @s add zb.flies",
                                 "execute if entity @s[tag=!zb.sleep] run function zb:boss/wake"])
    f["boss/beat"] = "\n".join(["execute if entity @s[tag=zb.sleep] run return run function zb:boss/asleep", "function zb:boss/watch", "execute if score @s zb.job matches 1.. run return run function zb:boss/act",
                                "execute if score @s zb.cd > #now zb.t run return 0", f"execute unless entity @a[distance=..30,{G},limit=1] run return 0", "function zb:boss/choose"])
    f["boss/asleep"] = f"""
execute unless entity @a[distance=..12,gamemode=!spectator,limit=1] run return 0
function zb:boss/wake
"""
    f["boss/lie"] = "\n".join(["# a statue among the stones of its hall, until somebody comes too near", "tag @s add zb.sleep", "tag @s remove zb.down", "tag @s remove zb.dive", "scoreboard players set @s zb.job 0", "data merge entity @s {NoAI:1b,Invulnerable:1b,Silent:1b}"] + pose(fb.FALL) + ["attribute @s minecraft:movement_speed modifier remove zb:rage", "scoreboard players operation #id zb.t = @s zb.id", "scoreboard players set #tint zb.t 7368816", "execute if entity @s[type=zb:rotroot] run scoreboard players set #tint zb.t 12106936",
                              f"execute as @e[{BODY},distance=..9] if score @s zb.id = #id zb.t run function zb:boss/grey", "function zb:boss/unbar"])
    f["boss/grey"] = 'execute store result entity @s item.components."minecraft:custom_model_data".colors[0] int 1 run scoreboard players get #tint zb.t\ntag @s add zb.red'
    f["boss/wake"] = "\n".join(["tag @s remove zb.sleep", "data merge entity @s {Invulnerable:0b,Silent:0b}", "scoreboard players set @s zb.phase 1", "scoreboard players set @s zb.job 9", "scoreboard players set @s zb.step 0", "scoreboard players set @s zb.quiet 0", "scoreboard players operation @s zb.wait = #now zb.t", "scoreboard players add @s zb.wait 300",
                                "# half as much health again for every further player", "execute store result score #n zb.t if entity @a[distance=..48,gamemode=!spectator]", "execute if score #n zb.t matches 5.. run scoreboard players set #n zb.t 5", "scoreboard players remove #n zb.t 1", "execute store result storage zb:t n double 0.5 run scoreboard players get #n zb.t", "function zb:boss/party with storage zb:t",
                                "tag @s add zb.heal", "function zb:foe/hold"] + by("rise"))
    f["boss/party"] = "attribute @s minecraft:max_health modifier remove zb:party\n$attribute @s minecraft:max_health modifier add zb:party $(n) add_multiplied_base"
    for n in BOSSES:
        f[f"boss/{n}/rise"] = "\n".join(["title @a[distance=..40] times 8 50 20", f'title @a[distance=..40] subtitle {{translate:"{ID}.boss.{n}.title",color:"gray"}}', f'title @a[distance=..40] title {{translate:"entity.{ID}.{n}",color:"{FOE[n]["color"]}",bold:true}}',
                                         f"execute store result bossbar zb:{n} max run attribute @s minecraft:max_health get", f"bossbar set zb:{n} visible true"])
        f[f"boss/{n}/bar"] = f"execute store result bossbar zb:{n} value run data get entity @s Health\nbossbar set zb:{n} players @a[distance=..48]\nscoreboard players set #bars zb.t 1"
        f[f"boss/{n}/unbar"] = f"bossbar set zb:{n} players"
    f["boss/bar"] = "\n".join(by("bar"))
    f["boss/unbar"] = "\n".join(by("unbar"))
    f["boss/bars_off"] = "\n".join(["scoreboard players set #bars zb.t 0"] + [f"bossbar set zb:{n} players" for n in BOSSES])
    f["boss/watch"] = f"""
# half of its health gone: it rages from now on
execute if entity @s[tag=zb.heal] run function zb:boss/healing
execute store result score #h zb.t run data get entity @s Health
execute store result score #m zb.t run attribute @s minecraft:max_health get
scoreboard players operation #h zb.t *= #2 zb.t
execute if score @s zb.phase matches 1 if score @s zb.job matches ..0 if score #h zb.t < #m zb.t run function zb:boss/rage
# it does not leave its hall, and lies down again when nobody is there any more
execute if entity @s[tag=zb.homed] unless entity @e[type=minecraft:marker,tag=zb.lair,distance=..34] run function zb:boss/home
execute if entity @a[distance=..44,gamemode=!spectator,limit=1] run return run scoreboard players set @s zb.quiet 0
scoreboard players add @s zb.quiet 1
execute if score @s zb.quiet matches 60.. if entity @s[tag=zb.homed] run function zb:boss/retire
"""
    f["boss/healing"] = "tag @s remove zb.heal\nexecute store result entity @s Health float 1 run attribute @s minecraft:max_health get 1"
    f["boss/home"] = "\n".join(["scoreboard players operation #den zb.t = @s zb.den", "tag @s add zb.back", "execute as @e[type=minecraft:marker,tag=zb.lair] if score @s zb.den = #den zb.t run tp @e[tag=zb.back] @s", "tag @s remove zb.back", "execute at @s run particle minecraft:poof ~ ~2 ~ 1 1.6 1 .05 60"])
    f["boss/retire"] = "scoreboard players set @s zb.quiet 0\nfunction zb:boss/home\ntag @s add zb.heal\nfunction zb:boss/healing\nexecute at @s run function zb:boss/lie"
    f["boss/rage"] = "\n".join(["scoreboard players set @s zb.phase 2", "scoreboard players set @s zb.job 8", "scoreboard players set @s zb.step 0", "scoreboard players operation @s zb.wait = #now zb.t", "attribute @s minecraft:movement_speed modifier add zb:rage 0.2 add_multiplied_base", "particle minecraft:explosion_emitter ~ ~2.4 ~", sound("entity.warden.sonic_boom", 1.4, .6)])
    f["boss/choose"] = "\n".join(["scoreboard players set @s zb.step 0", "# in a rage it calls its own, every half a minute, while there are few of them", "execute store result score #g zb.t if entity @e[tag=zb.warder,distance=..44]", "execute if score @s zb.phase matches 2 if score @s zb.wait <= #now zb.t if score #g zb.t matches ..4 run return run scoreboard players set @s zb.job 4",
                                  "execute store result score #a zb.t run random value 1..2", "scoreboard players operation @s zb.si += #a zb.t", "execute if score @s zb.si matches 4.. run scoreboard players remove @s zb.si 3", "scoreboard players operation @s zb.job = @s zb.si"])
    f["boss/act"] = "\n".join(["scoreboard players add @s zb.step 1", "tag @s add zb.now", "function zb:boss/act_by", "tag @e[tag=zb.now] remove zb.now"])
    f["boss/act_by"] = "\n".join(by("act"))
    f["boss/over"] = f"""
scoreboard players set @s zb.job 0
scoreboard players set @s zb.step 0
scoreboard players set @s zb.pose 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 60
execute if score @s zb.phase matches 2 run scoreboard players remove @s zb.cd 25
execute if entity @s[tag=!zb.flies] run {FREE}
function zb:foe/hold
"""
    # ---- the end of a boss: its body stays, falls and goes out
    f["boss/bodies"] = f"""
execute as @e[type=minecraft:item_display,tag=zb.dying] at @s run function zb:boss/dying
execute as @e[type=minecraft:item_display,tag=zb.bb,tag=!zb.held,tag=!zb.dying] at @s run function zb:boss/gone
tag @e[type=minecraft:item_display,tag=zb.bb,tag=zb.held,tag=!zb.dying] remove zb.held
"""
    f["boss/gone"] = "\n".join(["tag @s add zb.dying", "tag @s add zb.held", "scoreboard players set @s zb.step 0", "scoreboard players operation #den zb.t = @s zb.den", "execute as @e[type=minecraft:marker,tag=zb.lair] if score @s zb.den = #den zb.t run function zb:lair/rest", "function zb:boss/bars_off", f"scoreboard players set #f zb.t {fb.FALL}", "function zb:body/still",
                                sound("entity.wither.death", 1, 1.3, 64), "particle minecraft:explosion_emitter ~ ~2 ~"])
    f["boss/dying"] = "\n".join(["scoreboard players add @s zb.step 1", "particle minecraft:end_rod ~ ~2 ~ 1.4 1.6 1.4 .05 14", "particle minecraft:large_smoke ~ ~1.2 ~ 1.4 1 1.4 .02 12", "execute if score @s zb.step matches 3 run particle minecraft:explosion ~ ~2 ~ 1.4 1.4 1.4 0 6", "execute if score @s zb.step matches 6 run particle minecraft:explosion ~ ~2 ~ 1.4 1.4 1.4 0 10",
                                 "execute if score @s zb.step matches 9.. run function zb:boss/last"])
    f["boss/last"] = "\n".join(["particle minecraft:explosion_emitter ~ ~1.6 ~", "particle minecraft:totem_of_undying ~ ~1.6 ~ 1 1 1 .5 120", sound("entity.generic.explode", 1.4, .8, 48), sound("ui.toast.challenge_complete", 1, 1, 48, "master")]
                               + [f"summon minecraft:experience_orb ~{x} ~1 ~{z} {{Value:60}}" for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, -.7))] + ["kill @s"])

    # ---- the lair: a marker in the middle of the hall
    f["lair/look"] = "\n".join(["execute store result score #d zb.t run difficulty", "execute if score #d zb.t matches 0 run return 0", "execute if score @s zb.wait > #now zb.t run return 0", "execute unless score @s zb.den matches 1.. run function zb:lair/number",
                                "scoreboard players operation #den zb.t = @s zb.den", "scoreboard players set #alive zb.t 0", "execute as @e[tag=zb.boss] if score @s zb.den = #den zb.t run scoreboard players set #alive zb.t 1", "# one that is falling just now still has its body here",
                                "execute as @e[type=minecraft:item_display,tag=zb.bb] if score @s zb.den = #den zb.t run scoreboard players set #alive zb.t 1", "execute if score #alive zb.t matches 1 run return 0", "execute unless entity @a[distance=..42,limit=1] run return 0"]
                               + [f"execute if entity @s[tag=zb.l_{n}] run return run function zb:lair/{n}" for n in BOSSES])
    f["lair/number"] = "scoreboard players add #next zb.id 1\nscoreboard players operation @s zb.den = #next zb.id"
    f["lair/rest"] = f"scoreboard players operation @s zb.wait = #now zb.t\nscoreboard players add @s zb.wait {REST}"
    for n in BOSSES:
        g = FOE[n]["guards"]
        f[f"lair/{n}"] = "\n".join([f'summon zb:{n} ~ ~ ~ {{Tags:["zb.sleep","zb.homed","zb.fresh"],PersistenceRequired:1b,NoAI:1b,Invulnerable:1b,Silent:1b}}', "execute rotated as @s run tp @e[tag=zb.fresh] ~ ~ ~ ~ 0", "scoreboard players operation @e[tag=zb.fresh] zb.den = #den zb.t",
                                    "execute as @e[tag=zb.fresh] at @s run function zb:body/dress", "execute as @e[tag=zb.fresh] at @s run function zb:boss/lie", "tag @e[tag=zb.fresh] remove zb.fresh"]
                                   + [f'summon zb:{g} ~{x} ~.5 ~{z} {{Tags:["zb.warder"],PersistenceRequired:1b}}' for x, z in ((7, 5), (-7, 5), (0, -8), (6, -6))[:3 if n in ("rotroot", "voltar") else 4]])

    # ---- the tricks: for every boss a table of beats, five ticks each
    crack = lambda block, n=60, r=1.6: f'particle minecraft:block{{block_state:"minecraft:{block}"}} ~ ~.2 ~ {r} .1 {r} .1 {n}'
    victims = lambda r=28: f"@a[distance=..{r},{G}]"
    circle = lambda r, particle: [f"function zb:fx/ring/{ring_name(r, particle)}"]
    rings = {}

    def ring_name(r, particle):
        name = {TEAL: "teal", SPARK: "spark", SNOW: "snow", FLAME: "flame", SPORE: "spore"}[particle] + "_" + str(r).replace(".", "_")
        rings[name] = ring(r, particle)
        return name

    def around(r, n, start=0):
        return [(r * math.cos(2 * math.pi * k / n + start), r * math.sin(2 * math.pi * k / n + start)) for k in range(n)]

    call = lambda n, k=3, r=4.5: [f'summon zb:{FOE[n]["guards"]} ~{x:.1f} ~.6 ~{z:.1f} {{Tags:["zb.warder"]}}' for x, z in around(r, k, .5)] + [f"execute positioned ~{x:.1f} ~.8 ~{z:.1f} run particle minecraft:poof ~ ~ ~ .3 .5 .3 .03 12" for x, z in around(r, k, .5)]
    roar = {"gromm": ("entity.ravager.roar", 2, .5), "ignar": ("entity.ender_dragon.growl", 1.6, .8), "krista": ("entity.illusioner.prepare_blindness", 2, .8), "rotroot": ("entity.creaking.activate", 2, .5), "voltar": ("entity.ender_dragon.growl", 1.6, 1.5)}
    aura = {"gromm": f"{TEAL} ~ ~2.6 ~ 1.6 1.8 1.6 0 40", "ignar": f"{FLAME} ~ ~2 ~ 1.4 1.6 1.4 .06 60", "krista": f"{SNOW} ~ ~2 ~ 1.4 1.8 1.4 .08 70", "rotroot": f"{SPORE} ~ ~2.6 ~ 1.8 1.8 1.8 0 50", "voltar": f"{SPARK} ~ ~2 ~ 2.4 1.2 2.4 .5 60"}
    wave = lambda particle, block, dmg: {1: [STOP, FACE] + pose(fb.RAISE) + circle(3, particle), 2: circle(3, particle), 3: pose(fb.HIT + 1) + [sound("entity.generic.explode", 1.3, .6), crack(block)],
                                         **{4 + i: circle(r, particle) + [f'particle minecraft:block{{block_state:"minecraft:{block}"}} ~{x:.1f} ~.2 ~{z:.1f} .3 .2 .3 .1 5' for x, z in around(r, 10, i)] + strike(f"{r - 1.6:.1f}..{r + 1.4:.1f}", dmg, more=",nbt={OnGround:1b}") for i, r in enumerate((3, 5.5, 8, 10.5, 13))}, 10: [OVER]}
    act = {}
    act["gromm"] = {
        1: {1: [STOP, FACE] + pose(fb.RAISE) + [sound("entity.warden.attack_impact", 1.6, .5)] + circle(5.5, TEAL), 2: circle(5.5, TEAL), 3: circle(5.5, TEAL), 4: circle(5.5, TEAL),
            5: pose(fb.HIT + 1) + strike(5.6, 11) + [f"execute as @a[distance=..5.6,{G}] run effect give @s minecraft:levitation 1 8 true", sound("entity.generic.explode", 1.6, .7), "particle minecraft:explosion ~ ~.6 ~ 2 .3 2 0 8", crack("deepslate", 90, 3)] + [fx("spike_teal", f"~{x:.1f} ~ ~{z:.1f}", 1.7 + .3 * (i % 2), 16, 47 * i) for i, (x, z) in enumerate(around(4.4, 7))], 9: [OVER]},
        2: wave(TEAL, "deepslate_tiles", 7),
        3: {1: [STOP] + pose(fb.CAST) + [sound("entity.ravager.roar", 1.8, .6)], **{k: [f"execute at {victims()} run function zb:boss/gromm/boulder"] for k in (2, 4, 6)}, 9: [OVER]},
    }
    f["boss/gromm/boulder"] = "\n".join([f'summon minecraft:falling_block ~{x} ~13 ~{z} {{BlockState:{{Name:"minecraft:{b}"}},Time:1,CancelDrop:1b,DropItem:0b,HurtEntities:1b,FallHurtAmount:1.2f,FallHurtMax:12}}' for x, z, b in ((0, 0, "deepslate"), (1, 0, "cobbled_deepslate"), (0, 1, "cobbled_deepslate"), (-2.4, 1.6, "deepslate"), (2, -2.6, "tuff"))] + circle(1.6, TEAL) + [sound("block.deepslate.break", 1.4, .5, 20)])
    act["ignar"] = {
        1: {1: [STOP, FACE] + pose(fb.CAST) + [sound("entity.blaze.burn", 1.6, .6), f"particle {FLAME} ^ ^2.6 ^2 .3 .3 .3 .02 20"], 2: [f"particle {FLAME} ^ ^2.6 ^2 .4 .4 .4 .02 30"],
            **{k: [f"particle {FLAME} ^{x * d * .2:.2f} ^{2.4 - .16 * d:.2f} ^{d} {.12 * d:.2f} .3 {.12 * d:.2f} .03 9" for d in (2, 4, 6, 8, 10) for x in (-1, 0, 1)] + strike(2.6, 5, "fireball", "^ ^ ^3.4") + strike(3.6, 5, "fireball", "^ ^ ^7.4") + [f"execute positioned ^ ^ ^3.4 run {burn(2.6)}", f"execute positioned ^ ^ ^7.4 run {burn(3.4)}", sound("item.firecharge.use", 1.4, .6)] for k in (3, 4, 5, 6)}, 8: [OVER]},
        2: {1: [STOP] + pose(fb.RAISE) + [sound("entity.ender_dragon.growl", 1.2, .7)], **{k: [f"execute at {victims()} run function zb:boss/ignar/meteor"] for k in (2, 4, 6)}, 10: [OVER]},
        3: {1: [STOP, FACE] + pose(fb.RAISE) + [sound("entity.ravager.attack", 1.8, .6)] + [f"particle {FLAME} ^ ^.2 ^{d} .1 .1 .1 .01 4" for d in range(1, 11)], 2: [FACE], 3: [f"particle {FLAME} ^ ^.2 ^{d} .1 .1 .1 .01 4" for d in range(1, 11)],
            4: pose(fb.HIT + 1) + [FREE] + leap(1.35, .34) + [sound("item.trident.riptide_2", 1.4, .6)], **{k: strike(3.4, 10) + [f"particle {FLAME} ~ ~1.4 ~ 1 1 1 .08 40"] for k in (5, 6, 7)}, 9: [OVER]},
    }
    f["boss/ignar/meteor"] = "\n".join(circle(2.6, FLAME) + ["execute positioned ~ ~18 ~ rotated 0 90 run function zb:shot/meteor", "execute positioned ~3.4 ~20 ~-2 rotated 0 90 run function zb:shot/meteor"])
    act["krista"] = {
        1: {1: [STOP, FACE] + pose(fb.CAST) + [sound("entity.evoker.prepare_attack", 1.4, 1.5), f"particle {SNOW} ^ ^3 ^1.4 .4 .4 .4 .02 30"],
            **{k: [FACE] + [f"execute positioned ~ ~3 ~ facing entity @p[distance=..32,{G}] eyes rotated ~{a} ~ positioned ^ ^ ^1.4 run function zb:shot/icicle" for a in fan] + [sound("block.glass.break", 1, 1.7)] for k, fan in ((3, (0,)), (4, (-14, 14)), (5, (0,)), (6, (-22, 0, 22)), (7, (-9, 9)))}, 8: [OVER]},
        2: {1: [STOP] + pose(fb.RAISE) + [sound("entity.illusioner.cast_spell", 1.6, .8), f'execute at {victims()} run summon minecraft:marker ~ ~ ~ {{Tags:["zb.mk_krista"]}}'], **{k: ["execute at @e[type=minecraft:marker,tag=zb.mk_krista] run function zb:boss/krista/frost"] for k in (2, 3, 4, 5)},
            6: pose(fb.HIT + 1) + ["execute as @e[type=minecraft:marker,tag=zb.mk_krista] at @s run function zb:boss/krista/burst"], 9: [OVER]},
        3: {1: [STOP] + pose(fb.CAST) + [sound("entity.illusioner.mirror_move", 1.6, 1), f"particle {SNOW} ~ ~2 ~ .8 1.6 .8 .1 90"], 2: ["function zb:boss/krista/step"], 3: [f"particle {SNOW} ~ ~2 ~ .8 1.6 .8 .1 90"] + pose(fb.RAISE),
            5: pose(fb.HIT + 1) + [f"execute positioned ~ ~1.4 ~ rotated {a} 0 positioned ^ ^ ^1.6 run function zb:shot/icicle" for a in range(0, 360, 36)] + [sound("block.glass.break", 1.6, .8)], 8: [OVER]},
    }
    f["boss/krista/frost"] = "\n".join(circle(3, SNOW) + [f"particle {SNOW} ~ ~.4 ~ 1.4 .2 1.4 .01 8"])
    f["boss/krista/burst"] = "\n".join(strike(3.1, 8, "freeze") + [f"execute as @a[distance=..3.1,{G}] run effect give @s minecraft:slowness 4 5", sound("block.glass.break", 1.6, .6), 'particle minecraft:block{block_state:"minecraft:blue_ice"} ~ ~.6 ~ 1.4 .6 1.4 0 60'] + [fx("spike_ice", f"~{x:.1f} ~ ~{z:.1f}", s, 18, 60 * i) for i, (x, z, s) in enumerate([(0, 0, 2.3)] + [(x, z, 1.5) for x, z in around(1.9, 5)])] + ["kill @s"])
    f["boss/krista/step"] = "\n".join(["# to the other side of the player, where there is room"] + [f"execute at @p[distance=..32,{G}] rotated ~{a} 0 positioned ^ ^ ^6 if block ~ ~ ~ {AIR} if block ~ ~2 ~ {AIR} unless block ~ ~-1 ~ {AIR} facing entity @p feet run return run tp @s ~ ~ ~ ~ 0" for a in (180, 130, 230, 90, 270)])
    marks = ["execute at @e[type=minecraft:marker,tag=zb.mk_rotroot] run function zb:boss/rotroot/warn"]
    seek = [f'execute at {victims()} run summon minecraft:marker ~ ~ ~ {{Tags:["zb.mk_rotroot"]}}', sound("block.roots.break", 1.4, .5)]
    burst = ["execute as @e[type=minecraft:marker,tag=zb.mk_rotroot] at @s run function zb:boss/rotroot/burst"]
    act["rotroot"] = {
        1: {1: [STOP] + pose(fb.RAISE) + seek, 2: marks, 3: marks, 4: pose(fb.HIT + 1) + burst, 5: pose(fb.RAISE) + seek, 6: marks, 7: marks, 8: pose(fb.HIT + 1) + burst, 9: pose(fb.RAISE) + seek, 10: marks, 11: marks, 12: pose(fb.HIT + 1) + burst, 14: [OVER]},
        2: {1: [STOP] + pose(fb.CAST) + [sound("block.fungus.break", 2, .4), f"particle {SPORE} ~ ~2 ~ 2 1.4 2 0 60"], 3: [f"execute at {victims()} run function zb:boss/rotroot/spores", "function zb:boss/rotroot/spores"] + [f"execute positioned ~{x:.1f} ~ ~{z:.1f} run function zb:boss/rotroot/spores" for x, z in around(5, 3, 1)] + [sound("entity.puffer_fish.blow_out", 1.6, .5)], 6: [OVER]},
        3: {1: [STOP] + pose(fb.CAST) + [sound("block.beacon.activate", 1.4, .7)], **{k: ["function zb:boss/rotroot/mend"] for k in range(2, 10)}, 10: [OVER]},
    }
    f["boss/rotroot/warn"] = f'particle minecraft:block{{block_state:"minecraft:rooted_dirt"}} ~ ~.1 ~ .8 .1 .8 0 14\nfunction zb:fx/ring/{ring_name(1.8, SPORE)}'
    f["boss/rotroot/burst"] = "\n".join(strike(2, 9) + [f"execute as @a[distance=..2,{G}] run effect give @s minecraft:slowness 2 4", sound("block.mangrove_roots.break", 1.6, .6), crack("mangrove_roots", 40, .9)] + [fx("spike_root", f"~{x:.1f} ~ ~{z:.1f}", s, 14, 70 * i) for i, (x, z, s) in enumerate([(0, 0, 2.2)] + [(x, z, 1.5) for x, z in around(1.3, 4, .4)])] + ["kill @s"])
    f["boss/rotroot/spores"] = f'summon minecraft:area_effect_cloud ~ ~.1 ~ {{Radius:2.8f,Duration:110,WaitTime:8,RadiusPerTick:-0.01f,potion_contents:{{potion:"minecraft:poison"}}}}\nparticle {SPORE} ~ ~.8 ~ 1.4 .5 1.4 0 30'
    f["boss/rotroot/mend"] = f"""
# it drinks from the ground; a blow breaks it off
execute store result score #h zb.t run data get entity @s HurtTime
execute if score #h zb.t matches 1.. run return run {OVER}
execute store result score #h zb.t run data get entity @s Health
scoreboard players add #h zb.t 5
execute store result entity @s Health float 1 run scoreboard players get #h zb.t
particle minecraft:happy_villager ~ ~2.4 ~ 1.6 1.8 1.6 0 30
{sound("block.beacon.ambient", 1.6, 1.6)}
"""
    bolt_marks = [f'execute at {victims()} run summon minecraft:marker ~ ~ ~ {{Tags:["zb.mk_voltar"]}}', sound("block.trial_spawner.about_to_spawn_item", 1.6, 1.2)]
    bolts = ["execute as @e[type=minecraft:marker,tag=zb.mk_voltar] at @s run function zb:boss/voltar/bolt"]
    warn = [f"execute at @e[type=minecraft:marker,tag=zb.mk_voltar] run function zb:fx/ring/{ring_name(1.8, SPARK)}"]
    act["voltar"] = {
        1: {1: pose(fb.CAST) + bolt_marks, 2: warn, 3: warn, 4: bolts, 5: bolt_marks, 6: warn, 7: warn, 8: bolts, 9: bolt_marks, 10: warn, 11: warn, 12: bolts, 13: [OVER]},
        2: {1: pose(fb.RAISE) + [sound("entity.phantom.swoop", 2, .6), sound("entity.ender_dragon.growl", 1.2, 1.6)], 3: pose(fb.HIT) + ["tag @s add zb.dive", sound("entity.ender_dragon.flap", 2, .8)], 11: ["execute if entity @s[tag=zb.dive] run function zb:boss/voltar/land"], (12, 29): ["particle minecraft:electric_spark ~ ~1 ~ 1.6 .4 1.6 .1 4"], 30: ["tag @s remove zb.down", "tag @s remove zb.dive", OVER, sound("entity.ender_dragon.flap", 2, 1.2)]},
        3: {1: pose(fb.CAST) + [sound("block.conduit.activate", 1.6, 1.4)], **{k: [f"execute positioned ~ ~1.6 ~ facing entity @p[distance=..40,{G}] eyes positioned ^ ^ ^2.6 run function zb:shot/spark", sound("entity.breeze.shoot", 1.4, 1)] for k in (2, 3, 4, 5, 6)}, 8: [OVER]},
    }
    f["boss/voltar/bolt"] = "\n".join(strike(2, 9, "lightning_bolt") + [fx("bolt", "~ ~ ~", 6.5, 4, 0), f"particle {SPARK} ~ ~.4 ~ .8 .4 .8 .6 50", "particle minecraft:end_rod ~ ~1 ~ .3 1.2 .3 .12 24", sound("entity.lightning_bolt.thunder", 1.4, 1.3, 48), sound("entity.lightning_bolt.impact", 1, 1.2, 32), "kill @s"])
    # It swims in the air: round the player, six to eight blocks above the ground.
    f["boss/voltar/fly"] = f"""
execute if entity @s[tag=zb.down] run return run execute if block ~ ~-.3 ~ {AIR} run tp @s ~ ~-.3 ~
execute if entity @s[tag=zb.dive] run return run function zb:boss/voltar/dive
execute unless entity @a[distance=..44,{G},limit=1] run return run function zb:boss/voltar/round
execute if entity @a[distance=..10,{G},limit=1] facing entity @p[{G}] feet rotated ~118 0 run tp @s ^ ^ ^.4 ~ ~
execute if entity @a[distance=10.01..15,{G},limit=1] unless entity @a[distance=..10,{G},limit=1] facing entity @p[{G}] feet rotated ~80 0 run tp @s ^ ^ ^.42 ~ ~
execute unless entity @a[distance=..15,{G},limit=1] facing entity @p[{G}] feet rotated ~18 0 run tp @s ^ ^ ^.46 ~ ~
execute at @s run function zb:boss/voltar/height
"""
    f["boss/voltar/height"] = f"""
execute unless block ~ ~-1 ~ {AIR} run return run tp @s ~ ~.4 ~
execute unless block ~ ~-5 ~ {AIR} run return run tp @s ~ ~.14 ~
execute if block ~ ~-7 ~ {AIR} run tp @s ~ ~-.12 ~
"""
    f["boss/voltar/round"] = "execute rotated ~2.4 0 run tp @s ^ ^ ^.3 ~ ~\nexecute at @s run function zb:boss/voltar/height"
    f["boss/voltar/dive"] = "\n".join([f"execute if entity @a[distance=..2.8,{G},limit=1] run return run function zb:boss/voltar/ram", f"execute unless entity @a[distance=..44,{G},limit=1] run return run function zb:boss/voltar/land", f"execute facing entity @p[{G}] feet run tp @s ^ ^ ^.85 ~ 0", f"particle {SPARK} ~ ~1.4 ~ .6 .6 .6 .2 6"])
    f["boss/voltar/ram"] = "\n".join(["tag @s add zb.now"] + strike(3.4, 10) + [f"execute as @a[distance=..3.4,{G}] run effect give @s minecraft:levitation 1 6 true", "tag @s remove zb.now", "particle minecraft:explosion ~ ~1 ~ 1 .4 1 0 4", sound("entity.generic.explode", 1.2, 1.3), "function zb:boss/voltar/land"])
    f["boss/voltar/land"] = "\n".join(["# spent, it lies on the ground for four seconds: the time to strike", "tag @s remove zb.dive", "tag @s add zb.down", "scoreboard players set @s zb.step 11"] + pose(fb.FALL) + [sound("entity.phantom.hurt", 1.4, .7)])
    for n in BOSSES:
        act[n][4] = {1: ([STOP] if n != "voltar" else []) + pose(fb.CAST) + ["scoreboard players operation @s zb.wait = #now zb.t", "scoreboard players add @s zb.wait 640", sound(*roar[n]), f"particle {aura[n]}"], 3: call(n), 5: [OVER]}
        act[n][8] = {1: ([STOP] if n != "voltar" else []) + pose(fb.RAISE) + [sound(*roar[n]), f"particle {aura[n]}"], 3: [f"particle {aura[n]}"], 5: [OVER]}
        act[n][9] = {1: ([STOP] if n != "voltar" else []) + pose(fb.RAISE) + [sound(*roar[n]), f"particle {aura[n]}"], 2: [f"particle {aura[n]}"], 4: [f"particle {aura[n]}"], 8: [OVER]}
        f[f"boss/{n}/act"] = "\n".join(f"execute if score @s zb.job matches {j} run return run function zb:boss/{n}/act_{j}" for j in act[n])
        for j, beats in act[n].items():
            f[f"boss/{n}/act_{j}"] = "\n".join(f"execute if score @s zb.step matches {b if isinstance(b, int) else f'{b[0]}..{b[1]}'} run return run function zb:boss/{n}/act_{j}/{b if isinstance(b, int) else b[0]}" for b in beats)
            for b, lines in beats.items():
                f[f"boss/{n}/act_{j}/{b if isinstance(b, int) else b[0]}"] = "\n".join(lines)
    for name, lines in rings.items():
        f[f"fx/ring/{name}"] = "\n".join(lines)
    return [f"bossbar add zb:{n} {title(n)}" for n in BOSSES] + [f"bossbar set zb:{n} color {FOE[n]['bar']}\nbossbar set zb:{n} style notched_10\nbossbar set zb:{n} players" for n in BOSSES]


# ------------------------------------------------------------------ pictures
def egg(name):
    """The egg of a foe looks back."""
    c = Canvas(32)
    X, Y = c.x + .5, c.y + .5
    shell, glow = {"shardling": ("17181d 272a32 3a3f4a 545b69 737c8c", "5f1c8f a03be0 d98bff f8e4ff ffffff"), "cinderling": ("0c0809 1a1213 2b1e1f 41302f 5c4643", "d63a0c ff7a18 ffb52e ffe573 fffbd6"), "rimeguard": ("101c2e 1f3450 35557a 5b84ad 93bbdc", "0fa0ff 7fdcff c4f2ff e4faff ffffff"),
                   "rotling": ("3a0b2c 6b1746 a12a5e d2527c f090a8", "2f8a12 74e02a c1ff6a f4ffd8 ffffff"), "voltwisp": ("2a1a12 5a3320 96532c c97b42 eba96c", "12939a 2bd9cf ffe04a fff4a0 ffffff"), "gromm": ("17181d 272a32 3a3f4a 545b69 737c8c", "0a4f58 12939a 2bd9cf 7dfbe6 e6fffa"),
                   "ignar": ("0c0809 1f1315 3a2024 5c3436 8a5048", "8a1206 d63a0c ff7a18 ffb52e ffe573"), "krista": ("1d5fa8 3a86d0 6cb8ee a6defb d8f4ff", "0c2350 173c7c 4a8ad8 c4f2ff ffffff"), "rotroot": ("17110c 2a2018 42342a 5c4a3a 7c6650", "2f8a12 74e02a c1ff6a f4ffd8 ffffff"), "voltar": ("0a1026 131f48 1f3678 3157b0 5a8ae0", "a86a00 ffc21a ffe04a fff4a0 ffffff")}[name]
    shell, glow = ramp(shell), ramp(glow)
    half = np.where(Y < 19, 10.4 * np.sqrt(np.clip(1 - ((19 - Y) / 16.4) ** 2, 0, 1)), 10.4 * np.sqrt(np.clip(1 - ((Y - 19) / 10.4) ** 2, 0, 1)))
    m = np.abs(X - 16) < half
    c.paint(m, .85 - .62 * np.clip((X - 8 + Y - 6) / 30, 0, 1) + .07 * (np.sin(X * 2.1 + Y) * np.sin(Y * 1.6 - X * .4) > .35), shell)
    on = lambda mask, tone: c.paint(mask & m & (np.abs(X - 16) < half - .8), tone, glow, outline=False)
    zig = np.abs(((X * .9 + 1.7 * np.sin(Y * .55)) % 9) - 4.5) < .7
    on(zig & (Y > 21) | zig & (Y < 9.5), .45)
    for side in (-1, 1):  # slanted eyes
        u, v = (X - 16) * side - 4.6, Y - 15.6
        on((np.abs(u) < 3) & (np.abs(v + u * -.35) < 1.9 - .25 * np.abs(u)), .8); c.paint((np.abs(u + .2) < .7) & (np.abs(v) < 1.5) & m, .02, shell, outline=False)
    if name in BOSSES:  # a crown on the eggs of the bosses
        gold = ramp("7a5200 c98f0c ffcf2a fff0a0 fffbe0")
        c.paint(poly(X, Y, [(8, 9), (7, 2), (11.6, 5.4), (16, .8), (20.4, 5.4), (25, 2), (24, 9)]), .8 - .4 * np.clip((X - 8) / 18, 0, 1), gold)
        c.paint((np.abs(Y - 8.4) < .8) & (np.abs(X - 16) < 7), .95, gold, outline=False)
    else:
        for y in (22.6, 24.2):
            on((np.abs(X - 16) < 4.6) & (np.abs(Y - y - .8 * (np.floor(X) % 2)) < .8), .65)
    return c.outline().image()


def trophy(name):
    c = Canvas(32)
    X, Y = c.x + .5, c.y + .5
    r = np.hypot(X - 16, Y - 16)
    a = np.arctan2(Y - 16, X - 16)
    if name == "gromm":  # a stone heart with a gem in its cracks
        rock, gem = ramp("17181d 272a32 3a3f4a 545b69 737c8c 98a2b3"), ramp("0a4f58 12939a 2bd9cf 7dfbe6 e6fffa")
        heart = ((np.hypot(X - 11, Y - 11.6) < 6.8) | (np.hypot(X - 21, Y - 11.6) < 6.8) | (np.abs(X - 16) < (29 - Y) * .82) & (Y > 13)) & (Y < 29)
        c.paint(heart, .8 - .6 * np.clip((X + Y - 18) / 28, 0, 1) + .1 * (np.sin(X * 1.3) * np.sin(Y * 1.1 + X) > .3), rock)
        crack = (np.abs(X - 16 - 2.2 * np.sin(Y * .8)) < 1.5) | (np.abs(Y - 15 - 2 * np.sin(X * .7)) < 1.2) & (np.abs(X - 16) < 9)
        c.paint(heart & crack & (np.hypot(X - 16, Y - 17) < 10), .6 + .35 * (np.hypot(X - 16, Y - 16) < 5), gem, outline=False)
    elif name == "ignar":
        coal, fire = ramp("0c0809 1a1213 2b1e1f 41302f 5c4643"), ramp("8a1206 d63a0c ff7a18 ffb52e ffe573 fffbd6")
        c.paint((np.abs(X - 16) < 8.4 * np.sqrt(np.clip((Y - 2) / 22, 0, 1)) * (1 - .24 * np.abs(np.sin(Y * .8 + X * .5)))) & (Y < 21), np.clip((Y - 2) / 20, .1, .95), fire)
        lump = (r + 1.4 * np.sin(a * 5) + np.hypot(0, 0) < 9.4 + 0 * X) & (Y > 10) | (np.hypot((X - 16) / 1.1, Y - 21) < 8.2)
        c.paint(lump & (Y > 12), .7 - .5 * np.clip((X + Y - 28) / 20, 0, 1), coal)
        c.paint(lump & (Y > 13) & ((np.abs(np.sin(X * .8 + 1.2 * np.sin(Y * .7))) < .24) | (np.abs(np.sin(Y * .7 + X * .3)) < .16)), .75, fire, outline=False)
    elif name == "krista":
        ice, gold = ramp("0f4f9a 2f8fd6 74cdf5 c4f2ff ffffff"), ramp("3a5270 6486a8 9dbcd6 d0e6f6 ffffff")
        for x0, h, w, tone in ((16, 24, 3.4, .75), (10, 17, 2.8, .6), (22, 17, 2.8, .5), (5.6, 11, 2.2, .45), (26.4, 11, 2.2, .4)):
            d = np.abs(X - x0 - (x0 - 16) * -.05 * (Y - 25))
            c.paint((d < w * np.clip((Y - (25 - h)) / 6, 0, 1)) & (Y < 25), tone + .22 * (X < x0) + .1 * (np.floor(Y + X) % 7 == 0), ice)
        c.paint((np.abs(Y - 26) < 2.4) & (np.abs(X - 16) < 12.6), .75 - .4 * np.clip((X - 5) / 24, 0, 1), gold); c.paint(np.abs(X - 16) + np.abs(Y - 26) < 2.2, .95, ice)
    elif name == "rotroot":
        wood, sap = ramp("17110c 2a2018 42342a 5c4a3a 7c6650 9c866a"), ramp("0f3a08 2f8a12 74e02a c1ff6a f4ffd8")
        for k, (dx, w, ph) in enumerate(((0, 3.4, 0), (-6, 2.1, 1), (6, 2.2, 2.4))):
            c.paint((np.abs(X - 16 - dx * np.clip((Y - 9) / 12, 0, 1) - 1.6 * np.sin(Y * .4 + ph)) < w * np.clip((30 - Y) / 14, .3, 1)) & (Y > 7) & (Y < 30), .62 + .2 * (np.sin(X * 2.6 + Y * .4) > .2), wood)
        c.paint(np.hypot(X - 16, Y - 13) < 6.2, .7 - .4 * np.clip((X + Y - 24) / 14, 0, 1), wood)
        c.paint((np.hypot((X - 16) / 1.6, Y - 13) < 2.6), .75, sap); c.paint((np.abs(X - 16) < .9) & (np.abs(Y - 13) < 2.2), .02, wood, outline=False)
        c.paint(np.hypot((X - 22) + (Y - 5) * .7, (Y - 5) * .8) < 2.8, .7, ramp("16330f 27591b 3f8429 63ad3a 93d655")); c.paint(np.hypot((X - 11) - (Y - 4) * .7, (Y - 4) * .8) < 2.4, .55, ramp("16330f 27591b 3f8429 63ad3a 93d655"))
    else:
        orb, glow = ramp("0a1026 131f48 1f3678 3157b0 5a8ae0 9cc4ff"), ramp("a86a00 ffc21a ffe04a fff4a0 ffffff")
        for k in range(8):
            t = k * math.pi / 4
            c.paint((np.abs((X - 16) * math.sin(t) - (Y - 16) * math.cos(t) + 1.1 * np.sin(r * 1.3)) < .9) & (((X - 16) * math.cos(t) + (Y - 16) * math.sin(t)) > 7) & (r < 15.4 - 2.4 * (k % 2)), .7, glow)
        c.paint(r < 10.4, .78 - .55 * np.clip((X + Y - 22) / 22, 0, 1) + .12 * (np.sin(r * 1.9 - a * 2) > .3), orb)
        c.paint((np.hypot((X - 16) / 1.9, Y - 16) < 4), .72, glow); c.paint((np.abs(X - 16) < 1.1) & (np.abs(Y - 16) < 3.6), .02, orb, outline=False); c.paint(np.hypot(X - 12, Y - 11) < 1.6, .98, orb, outline=False)
    return c.outline().image()


# ------------------------------------------------------------------ things that fly or shoot out of the ground
def effects():
    """name -> model; the picture of each is its own."""
    from bodies import FIRE, ICE, LEAF, bark, crystal, flame, stone
    from model import Model
    out = {}

    def make(name, draw, skins, fit=1.0, size=64):
        m = Model(1, size, fit)
        draw(m)
        m.layout(); m.texture(lambda mat, face, w, h, who: skins[mat](face, w, h, who))
        out[name] = m

    def spikes(mat):
        def draw(m):
            for i, (x, z, w, h, ax, az) in enumerate(((8, 8, 5, 24, 4, -3), (4, 5, 3.4, 14, -16, 18), (12, 5, 3.4, 16, -14, -20), (5, 12, 3, 12, 18, 16), (12, 12, 3.4, 15, 16, -16))):
                with m.bone((ax, "x", (x, 0, z)), (az, "z", (x, 0, z))):
                    m.box(f"a{i}", (x - w / 2, -3, z - w / 2), (x + w / 2, h * .62, z + w / 2), mat, (45, "y", (x, 0, z)), ("down",), 6 if mat != "root" else 0)
                    m.box(f"b{i}", (x - w * .32, h * .6, z - w * .32), (x + w * .32, h, z + w * .32), "tip", (45, "y", (x, 0, z)), ("down",), 10)
        return draw

    make("spike_teal", spikes("rock"), {"rock": stone(fb.SLATE, None, fb.TEAL), "tip": crystal(fb.TEAL)})
    make("spike_ice", spikes("ice"), {"ice": crystal(ICE), "tip": crystal(ramp("74cdf5 c4f2ff e4faff ffffff"))})

    def root(m):
        for i, (x, z, w, lean, turn) in enumerate(((8, 8, 5, 10, 0), (5, 6, 3, 22, 130), (11, 10, 3, 24, 250))):
            with m.bone((turn, "y", (x, 0, z)), (lean, "x", (x, 0, z))):
                m.box(f"a{i}", (x - w / 2, -3, z - w / 2), (x + w / 2, 11, z + w / 2), "root")
                with m.bone((-28, "x", (x, 11, z))):
                    m.box(f"b{i}", (x - w * .36, 10, z - w * .36), (x + w * .36, 18, z + w * .36), "root")
                    with m.bone((-34, "x", (x, 18, z))):
                        m.box(f"c{i}", (x - w * .22, 17, z - w * .22), (x + w * .22, 23, z + w * .22), "tip", glow=10)
    make("spike_root", root, {"root": bark(ramp("17110c 2a2018 42342a 5c4a3a 7c6650"), None, fb.VENOM), "tip": crystal(fb.VENOM)})

    def bolt(m):
        x, y = 8.0, 0.0
        for i, (dx, h) in enumerate(((3, 6), (-5, 5), (4, 7), (-4, 5), (5, 6), (-3, 7), (2, 6))):
            a = math.degrees(math.atan2(-dx, h))
            m.box(f"s{i}", (x - .8, y - .4, 7.2), (x + .8, y + math.hypot(dx, h) + .4, 8.8), "bolt", (a, "z", (x, y, 8)), glow=15)
            if i in (1, 3, 4):
                m.box(f"t{i}", (x - .45, y, 7.5), (x + .45, y + 5, 8.5), "bolt", (-a * 1.5, "z", (x, y, 8)), glow=15)
            x, y = x + dx, y + h
    make("bolt", bolt, {"bolt": crystal(ramp("ffe04a fff4a0 ffffff ffffff"))}, .72)

    def ball(core, cloak, tail):
        def draw(m):
            m.box("core", (5, 5, 5), (11, 11, 11), "core", (45, "y", (8, 8, 8)), glow=15); m.box("core2", (5.4, 5.4, 5.4), (10.6, 10.6, 10.6), "core", (45, "x", (8, 8, 8)), glow=15)
            for i in range(tail):
                m.box(f"t{i}", (3, 8, 9), (13, 8, 24), "cloak", (180 / tail * i, "z", (8, 8, 8)), glow=15)
        return draw

    def fire_back(face, w, h, name):  # the flame lies on its side: hot at the ball, thin behind it
        im = flame(FIRE)("north", w, h, name)
        return im[::-1] if face in ("up",) else im
    make("ember", ball("core", "cloak", 3), {"core": crystal(ramp("d63a0c ff7a18 ffb52e ffe573 fffbd6")), "cloak": fire_back}, .9)
    make("meteor", ball("core", "cloak", 4), {"core": fb.molten(fb.CHAR, FIRE), "cloak": fire_back}, 1.0)
    make("spark", lambda m: [m.box("core", (5.4, 5.4, 5.4), (10.6, 10.6, 10.6), "core", (45, "y", (8, 8, 8)), glow=15), m.box("core2", (5.8, 5.8, 5.8), (10.2, 10.2, 10.2), "bolt", (45, "z", (8, 8, 8)), glow=15)] + [m.box(f"ray{i}", (7.3, 10, 7.3), (8.7, 15, 8.7), "bolt", (a, ax, (8, 8, 8)), glow=15) for i, (a, ax) in enumerate(((30, "x"), (150, "x"), (270, "x"), (90, "z"), (210, "z"), (330, "z")))], {"core": crystal(fb.BOLT), "bolt": crystal(ramp("3157c4 8db8ff d0e4ff ffffff"))}, .9)
    make("icicle", lambda m: [m.box("a", (6.4, 6.4, 1), (9.6, 9.6, 13), "ice", (45, "z", (8, 8, 8)), glow=9), m.box("tip", (7.2, 7.2, -5), (8.8, 8.8, 1.4), "tip", (45, "z", (8, 8, 8)), glow=13), m.box("b", (4.6, 7.4, 5), (6.4, 8.6, 12), "tip", (16, "y", (6, 8, 12)), glow=11), m.box("c", (9.6, 7.4, 5), (11.4, 8.6, 12), "tip", (-16, "y", (10, 8, 12)), glow=11)], {"ice": crystal(ICE), "tip": crystal(ramp("74cdf5 c4f2ff e4faff ffffff"))})
    return out


# ------------------------------------------------------------------ files
_built = {}


def built(name):
    if name not in _built:
        _built[name] = fb.build(name)
    return _built[name]


def scale(name):
    """What the display is made bigger by, so that the body stands as tall as it should."""
    k = FOE[name]
    if not k["tall"]:
        return k["scale"]
    m, top = built(name)[0], 0
    for b in m.boxes:
        for x in (b["lo"][0], b["hi"][0]):
            for y in (b["lo"][1], b["hi"][1]):
                for z in (b["lo"][2], b["hi"][2]):
                    top = max(top, (b["m"] @ np.array([x, y, z, 1]))[1])
    return k["tall"] * 16 / (top * fb.FIT[name])


def files(w, png, lang):
    """Everything of the foes but their functions. Gives what goes into the creative tab."""
    ru, en = lang["ru_ru"], lang["en_us"]
    tab = []
    for n, k in FOE.items():
        boss = n in BOSSES
        frames = built(n)
        ru[f"entity.{ID}.{n}"], en[f"entity.{ID}.{n}"] = k["ru"], k["en"]
        attributes = {"max_health": k["hp"], "attack_damage": k["dmg"], "movement_speed": k["speed"], "armor": k["armor"], "scale": k["box"], "follow_range": 40 if boss else 28, "knockback_resistance": 1 if boss else .25, "step_height": 1.6 if boss else 1.1}
        if boss:
            attributes |= {"fall_damage_multiplier": 0, "explosion_knockback_resistance": 1, "attack_knockback": 1, "armor_toughness": 4, "water_movement_efficiency": .8}
        w(f"data/{ID}/horizon/entity_type/{n}.json", {"template": "minecraft:zombie", "attributes": {f"minecraft:{a}": float(v) for a, v in attributes.items()}, "sounds": {s: v if v == "none" else f"minecraft:{v}" for s, v in k["sounds"].items()}, "shadow_radius": 0.0})
        pools = []
        for item, lo, hi, chance in k["drops"]:
            entry = {"type": "minecraft:item", "name": item.replace("zb:", ID + ":"), "modifier": [{"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]}
            pools.append({"rolls": 1, "entries": [entry], **({"condition": {"type": "minecraft:random_chance", "chance": chance}} if chance < 1 else {})})
        w(f"data/{ID}/loot_table/entities/{n}.json", {"type": "minecraft:entity", "pools": pools, "random_sequence": f"{ID}:entities/{n}"})
        if not boss:
            w(f"data/{ID}/tags/worldgen/biome/home_{n}.json", {"values": k["home"]})
            w(f"data/{ID}/neoforge/biome_modifier/home_{n}.json", {"type": "neoforge:add_spawns", "biomes": f"#{ID}:home_{n}", "spawners": [{"type": f"{ID}:{n}", "weight": k["weight"], "minCount": k["group"][0], "maxCount": k["group"][1]}]})
        else:
            ru[f"{ID}.boss.{n}"], en[f"{ID}.boss.{n}"] = f"{k['ru']}, {k['title'][0]}", f"{k['en']}, {k['title'][1]}"
            ru[f"{ID}.boss.{n}.title"], en[f"{ID}.boss.{n}.title"] = k["title"]
            names, told = TROPHY[n]
            png(f"item/heart_{n}", trophy(n))
            from ores import flat
            flat(w, f"heart_{n}")
            w(f"data/{ID}/horizon/item/heart_{n}.json", {"template": "minecraft:nether_star", "max_stack_size": 16, "rarity": "epic", "components": {"minecraft:lore": [{"translate": f"{ID}.heart_{n}.1", "color": "gray", "italic": False}, {"translate": f"{ID}.heart.use", "color": "gold", "italic": False}]}})
            ru[f"item.{ID}.heart_{n}"], en[f"item.{ID}.heart_{n}"] = names
            ru[f"{ID}.heart_{n}.1"], en[f"{ID}.heart_{n}.1"] = told
        it = f"{n}_spawn_egg"
        png(f"item/{it}", egg(n))
        from ores import flat
        flat(w, it)
        w(f"data/{ID}/horizon/item/{it}.json", {"template": "minecraft:zombie_spawn_egg", "components": {"minecraft:entity_data": {"id": f"{ID}:{n}"}}})
        ru[f"item.{ID}.{it}"], en[f"item.{ID}.{it}"] = f"Яйцо призыва: {k['ru']}", f"{k['en']} Spawn Egg"
        tab.append(f"{ID}:{it}")
        png(f"item/foe/{n}", frames[0].image)
        tints = [{"type": "minecraft:custom_model_data", "index": 0, "default": 16777215}]
        ref = lambda i: {"type": "minecraft:model", "model": f"{ID}:item/foe/{n}_{i}", "tints": tints}
        for i, m in enumerate(frames):
            w(f"assets/{ID}/models/item/foe/{n}_{i}.json", m.json(f"{ID}:item/foe/{n}", tint=True))
        w(f"assets/{ID}/items/foe/{n}.json", {"model": {"type": "minecraft:range_dispatch", "property": "minecraft:custom_model_data", "index": 0, "entries": [{"threshold": i, "model": ref(i)} for i in range(len(frames))], "fallback": ref(0)}})
    ru[f"{ID}.heart.use"], en[f"{ID}.heart.use"] = "Дайте питомцу: +3 очка прокачки", "Give it to a pet: +3 points to spend"
    for n, m in effects().items():
        png(f"item/fx/{n}", m.image)
        w(f"assets/{ID}/models/item/fx/{n}.json", m.json(f"{ID}:item/fx/{n}"))
        w(f"assets/{ID}/items/fx/{n}.json", {"model": {"type": "minecraft:model", "model": f"{ID}:item/fx/{n}"}})
    w(f"assets/{ID}/items/none.json", {"model": {"type": "minecraft:empty"}})
    return tab + [f"{ID}:heart_{n}" for n in BOSSES]


if __name__ == "__main__":
    import sys
    from PIL import Image
    pics = [egg(n) for n in NAMES] + [trophy(n) for n in BOSSES]
    fxs = effects()
    sheet = Image.new("RGBA", (8 * 200, 4 * 200), (96, 100, 106, 255))
    for i, im in enumerate(pics):
        sheet.alpha_composite(im.resize((192, 192), Image.NEAREST), (i % 8 * 200 + 4, i // 8 * 200 + 4))
    for i, (n, m) in enumerate(fxs.items()):
        m.json("x")
        sheet.alpha_composite(m.render((192, 192), 6, 40, 15, (8, 9, 8)), (i % 8 * 200 + 4, 600 + 4))
    sheet.save(sys.argv[1])
    print({n: round(scale(n), 2) for n in NAMES})
