"""The beasts as living things: kinds, taming, the order window, following, guarding, mining, fights and levels.

Everything here is what a data pack can do: functions, scores and the game's own window. In the texts of the functions
`zb:` stands for the mod's name. A tamed animal of the game (wolf, cat, parrot) gets the same window and orders.

How a beast is put together: the game sees a wolf that nobody can see, and a display with our model is moved to it every tick.
Scores that matter: zb.id ties the two together, zb.mode is the order (0 follow, 1 wait, 2 guard, 3 mine), zb.job is where a
miner is (0 looks for ore, 1 goes to it, 2 breaks it, 3 comes back). Foes (foes.py) are put together the same way."""
import json
import math

import numpy as np

import bodies
import foes
import halls
import window as ui
from draw import Canvas, bevel, poly, ramp

ID = "zyntra_beasts"
F = ui.FONT
LAST = 20  # the highest level
STAGES = (7, 14)  # levels at which it puts on steel, then gold
STEP = 64  # blocks looked at in one tick
PLACES = 8
CMD = 'item.components."minecraft:custom_model_data"'
RADII = (8, 9, 10, 11, 12)
NUMBERS = 2  # raise it whenever the numbers of the pets change: those of older worlds are then worked out anew

# hp; dmg in tenths; speed and size in thousandths; grow: size gained by a level.
KIND = {
    "stonemaw": dict(ru="Камнеед", en="Stonemaw", color="#4fe8d4", hp=50, dmg=50, speed=280, size=840, grow=14, weight=12,
                     home=["#minecraft:is_mountain", "#minecraft:is_hill", "minecraft:stony_shore", "minecraft:dripstone_caves", "minecraft:savanna_plateau", "minecraft:old_growth_pine_taiga"],
                     sounds=dict(ambient="minecraft:entity.sniffer.idle", hurt="minecraft:entity.sniffer.hurt", death="minecraft:entity.sniffer.death", step="minecraft:block.deepslate.step"),
                     drops=[("minecraft:raw_iron", 0, 2), ("minecraft:cobblestone", 1, 3)], gift=("Каменный удар бьёт всех врагов вокруг. Лучший добытчик", "A stone slam hits every foe around. The best miner")),
    "firemane": dict(ru="Огнегрив", en="Firemane", color="#ff9a3c", hp=40, dmg=75, speed=330, size=720, grow=12, weight=12,
                     home=["minecraft:desert", "#minecraft:is_badlands", "#minecraft:is_savanna"],
                     sounds=dict(ambient="minecraft:block.fire.ambient", hurt="minecraft:entity.hoglin.hurt", death="minecraft:entity.hoglin.death", step="minecraft:entity.wolf.step"),
                     drops=[("minecraft:blaze_powder", 0, 1), ("minecraft:charcoal", 0, 2)], gift=("Поджигает врага", "Sets its foe on fire")),
    "frostfang": dict(ru="Ледоклык", en="Frostfang", color="#9adcff", hp=48, dmg=65, speed=305, size=800, grow=13, weight=12,
                      home=["minecraft:snowy_plains", "minecraft:ice_spikes", "minecraft:snowy_taiga", "minecraft:grove", "minecraft:snowy_slopes", "minecraft:frozen_peaks", "minecraft:frozen_river", "minecraft:snowy_beach"],
                      sounds=dict(ambient="minecraft:entity.polar_bear.ambient", hurt="minecraft:entity.polar_bear.hurt", death="minecraft:entity.polar_bear.death", step="minecraft:block.snow.step"),
                      drops=[("minecraft:ice", 0, 2), ("minecraft:bone", 0, 2)], gift=("Замораживает врага на две секунды", "Freezes its foe solid for two seconds")),
    "woodward": dict(ru="Лесной страж", en="Woodward", color="#a4e05a", hp=68, dmg=50, speed=285, size=700, grow=11, weight=11,
                     home=["#minecraft:is_forest", "#minecraft:is_jungle", "minecraft:swamp", "minecraft:mangrove_swamp", "minecraft:old_growth_spruce_taiga"],
                     sounds=dict(ambient="minecraft:entity.horse.breathe", hurt="minecraft:entity.horse.hurt", death="minecraft:entity.horse.death", step="minecraft:block.moss.step"),
                     drops=[("minecraft:oak_log", 0, 2), ("minecraft:apple", 0, 1)], gift=("Лечит вас и себя в бою", "Heals you and itself in a fight")),
    "stormwing": dict(ru="Грозовик", en="Stormwing", color="#8ea6ff", hp=38, dmg=65, speed=350, size=720, grow=12, weight=8,
                      home=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:meadow", "minecraft:windswept_savanna", "minecraft:beach", "minecraft:cherry_grove"],
                      sounds=dict(ambient="minecraft:entity.phantom.ambient", hurt="minecraft:entity.phantom.hurt", death="minecraft:entity.phantom.death", step="minecraft:entity.chicken.step"),
                      drops=[("minecraft:glowstone_dust", 0, 3), ("minecraft:feather", 0, 2)], gift=("Молния бьёт до четырёх врагов", "Lightning strikes up to four foes")),
    "wolf": dict(color="#e8e2da", hp=40, dmg=40, speed=300, size=0, grow=0, gift=("Вой прибавляет ему сил", "Its howl makes it stronger")),
    "cat": dict(color="#ffb765", hp=10, dmg=30, speed=300, size=0, grow=0, gift=("Не боец, зато добывает руду", "No fighter, but it mines ore")),
    "parrot": dict(color="#ff6a5a", hp=6, dmg=30, speed=200, size=0, grow=0, gift=("Не боец, зато добывает руду", "No fighter, but it mines ore")),
}
NAMES = list(KIND)
OWN = bodies.BEASTS

SCORES = "id kind spot lvl xp need pts str vit dig mode rare sel cd t stage low hunt prey faint gcd job si wait reach tier luck dt quiet heal ver".split() + foes.SCORES

GROUND = ["stone", "andesite", "diorite", "granite", "gravel", "calcite", "tuff", "sand", "red_sand", "terracotta", "red_terracotta", "orange_terracotta", "yellow_terracotta", "white_terracotta", "brown_terracotta", "light_gray_terracotta",
          "moss_block", "mud", "ice", "packed_ice", "powder_snow"]

TEXT = {  # key: (Russian, English)
    "lvl": ("уровень %s", "level %s"),
    "follow": ("Следовать", "Follow"), "follow.tip": ("Ходит за вами и помогает, когда вы дерётесь", "Walks with you and helps when you fight"),
    "defend": ("Защищать", "Defend"), "defend.tip": ("Сам нападает на тех, кто охотится на вас", "Attacks by itself whoever hunts you"), "defend.no": ("Этот питомец не боец", "This pet is no fighter"),
    "mine": ("Добывать", "Mine"), "mine.tip": ("Ищет руду вокруг вас, добыча сразу попадает вам в инвентарь", "Looks for ore around you, what it digs goes straight to your bag"),
    "wait": ("Ждать", "Stay"), "wait.tip": ("Сидит на месте, пока не позовёте", "Sits here until you call"),
    "call": ("Ко мне", "Come here"), "call.tip": ("Сразу появляется рядом с вами", "Appears beside you at once"),
    "next": ("Другой", "Next pet"), "next.tip": ("Окно следующего вашего питомца", "The window of your next pet"),
    "any": ("Вся руда", "Any ore"), "any.tip": ("Сейчас добывает любую руду. Нажмите, чтобы брал только ценную", "Now it digs any ore. Press to take only precious ore"),
    "rare": ("Ценная", "Precious"), "rare.tip": ("Сейчас добывает только ценную руду. Нажмите, чтобы брал любую", "Now it digs only precious ore. Press to take any ore"),
    "grow": ("Прокачка", "Upgrade"), "grow.tip": ("Очков прокачки: %s. Их дают новые уровни", "Points to spend: %s. New levels give them"),
    "str": ("Сила %s", "Strength %s"), "str.tip": ("Урон +1.2 за очко. Не больше 10", "Damage +1.2 a point. Up to 10"),
    "vit": ("Здоровье %s", "Vitality %s"), "vit.tip": ("Здоровье +6 за очко. Не больше 10", "Health +6 a point. Up to 10"),
    "dig": ("Добыча %s", "Mining %s"), "dig.tip": ("Видит руду дальше, копает быстрее, берёт руду твёрже. На 3, 6 и 9 добычи больше", "Sees ore further, digs faster and harder ore. More drops at 3, 6 and 9"),
    "points": ("Очков прокачки: %s", "Points to spend: %s"), "back": ("Назад", "Back"), "close": ("Закрыть", "Close"),
    "say.follow": ("%s: иду за вами", "%s follows you"), "say.wait": ("%s: жду здесь", "%s waits here"), "say.defend": ("%s: охраняю вас", "%s guards you"), "say.mine": ("%s: ищу руду", "%s looks for ore"), "say.come": ("%s уже рядом", "%s is here"),
    "say.any": ("%s берёт любую руду", "%s takes any ore"), "say.rare": ("%s берёт только ценную руду", "%s takes only precious ore"),
    "say.none": ("%s: рядом руды нет, пойдёмте дальше", "%s: no ore nearby, let us move on"), "say.dug": ("%s: +%s опыта (%s/%s)", "%s: +%s experience (%s/%s)"),
    "say.level": ("%s: уровень %s! Очко прокачки ждёт в окне", "%s: level %s! A point to spend waits in the window"), "say.steel": ("%s надевает стальной доспех", "%s puts on steel armour"), "say.gold": ("%s надевает золотой доспех", "%s puts on golden armour"),
    "say.faint": ("%s без сил и отдыхает 15 секунд", "%s is worn out and rests for 15 seconds"), "say.rise": ("%s снова в строю", "%s is back on its feet"),
    "say.tamed": ("%s теперь с вами! Нажмите на него свистком, и откроется окно приказов", "%s is yours now! Use the whistle on it to open the window of orders"),
    "say.far": ("Питомец далеко. Он там, где вы его оставили", "Your pet is far away, where you left it"), "say.nobody": ("Рядом нет ваших питомцев", "None of your pets are near"), "say.alien": ("Это чужой питомец", "This pet is not yours"), "say.alone": ("Других питомцев рядом нет", "No other pets of yours are near"),
    "say.heart": ("%s получает силу босса: +3 очка прокачки", "%s takes in the strength of the boss: +3 points to spend"), "say.map": ("На карте отмечено ближайшее логово босса", "The map shows the nearest hall of a boss"), "say.nomap": ("Поблизости логов нет", "No hall is near"), "map.name": ("Карта: логово босса", "Map: a Boss's Hall"),
}


def t(key, *args, **style):
    """A translated text of ours as the game writes it in commands."""
    parts = [f'translate:"{ID}.{key}"']
    if args:
        parts.append("with:[" + ",".join(args) + "]")
    parts += [f"{k}:{v}" for k, v in style.items()]
    return "{" + ",".join(parts) + "}"


NAME = f'{{nbt:"name",storage:"{ID}:w",interpret:true}}'


def score(who, name="t"):
    return f'{{score:{{name:"{who}",objective:"zb.{name}"}}}}'


# ------------------------------------------------------------------ functions
def places():
    """Every block within the greatest radius, the nearest first, and how many lie within each radius."""
    n = RADII[-1]
    all_ = [(x * x + y * y + z * z, abs(y), x, y, z) for x in range(-n, n + 1) for y in range(-n, n + 1) for z in range(-n, n + 1) if x * x + y * y + z * z <= n * n + 2]
    all_.sort()
    return [p[2:] for p in all_], [math.ceil(sum(1 for p in all_ if p[0] <= r * r + 2) / STEP) for r in RADII]


def at(v):
    return f"~{v}" if v else "~"


def functions():
    f = {}
    of_foes = foes.functions(f, t)
    BODIES = [(i + 1, n) for i, n in enumerate(OWN)] + [(foes.KIND[n], n) for n in foes.NAMES]  # all that have a body of ours
    # ---- the frame of it all
    # What costs time here: a score written, 30 millionths of a second on a slow computer; a mob's data read, 70; a tag or a
    # near entity looked up, 2 to 15. So what goes on in every tick asks for tags only, all else has its own slower beat.
    f["load"] = "\n".join(
        [f"scoreboard objectives add zb.{s} dummy" for s in SCORES] + ["scoreboard objectives add zb.order trigger"] + [f"scoreboard players set #{n} zb.t {n}" for n in (2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 40)]
        + ["execute unless score #next zb.id matches 0.. run scoreboard players set #next zb.id 0", "scoreboard players add #now zb.t 0", "scoreboard players set #some zb.t 0", f"scoreboard players set #ver zb.t {NUMBERS}", "execute if score #told zb.t matches 1 run function zb:quiet/off"] + of_foes
        + [f"schedule function zb:every/{n} {first}t replace" for n, first in ((2, 1), (4, 2), (5, 3), (10, 5), (20, 9), (40, 17))]
        + [f"data modify storage zb:k {k} set value [{','.join(json.dumps(c, ensure_ascii=False) for c in v)}]" for k, v in (
            ("hp", ui._hp), ("xp", ui._xp), ("face", [ui.face(0, 0)] * 3 + [ui.face(k, s) for k in range(8) for s in range(3)]), ("color", ["white"] + [k["color"] for k in KIND.values()]))]
        + ["data modify storage zb:k name set value [" + ",".join('{text:""}' if n is None else f'{{translate:"entity.{ID if n in OWN else "minecraft"}.{n}",color:"{KIND[n]["color"]}"}}' for n in [None] + NAMES) + "]",
           "data modify storage zb:k gift set value [" + ",".join('{text:""}' if n is None else f'{{translate:"{ID}.gift.{n}"}}' for n in [None] + NAMES) + "]"])
    BODY = "type=minecraft:item_display,tag=zb.body"
    f["tick"] = "\n".join(["scoreboard players add #now zb.t 1", "execute as @a[scores={zb.order=1..}] at @s run function zb:order/run"]
                          + [f"execute as @e[type=zb:{n}] at @s run function zb:body/tick_{i + 1}" for i, n in enumerate(OWN)]
                          + ["execute if entity @e[tag=zb.miner,limit=1] run function zb:mine/all", "function zb:foe/newcomers", "execute if entity @e[tag=zb.fiend,limit=1] run function zb:foe/ticks", "execute if entity @e[tag=zb.boss,limit=1] run function zb:boss/ticks",
                             f"execute as @e[type=minecraft:item_display,tag=zb.shot] at @s run function zb:shot/fly", "function zb:fx/all"])
    beat = lambda n, lines: f"schedule function zb:every/{n} {n}t replace\n" + "\n".join(lines)
    f["every/2"] = beat(2, [f"execute unless entity @e[{BODY},tag=zb.walk,limit=1] run return 0", "scoreboard players add #walk zb.t 1", "execute unless score #walk zb.t matches 1..8 run scoreboard players set #walk zb.t 1"]
                        + [f"execute if score #walk zb.t matches {i} run return run function zb:step/{i}" for i in range(1, 9)])
    for i in range(8):  # the steps of all that walk: half of them half a stride behind; a runner takes two at once
        f[f"step/{i + 1}"] = "\n".join(f"execute as @e[{BODY},tag=zb.walk,{who}] run data modify entity @s {CMD}.floats[0] set value {k + 1}f" for who, k in (("tag=!zb.run,tag=!zb.odd", i), ("tag=!zb.run,tag=zb.odd", (i + 4) % 8), ("tag=zb.run,tag=!zb.odd", i * 2 % 8), ("tag=zb.run,tag=zb.odd", (i * 2 + 4) % 8)))
    f["every/4"] = beat(4, ["scoreboard players add #beat zb.t 1", "execute if score #beat zb.t matches 2.. run scoreboard players set #beat zb.t 0", "execute as @e[tag=zb.dressed,tag=!zb.fiend] at @s run function zb:body/look",
                            "execute unless entity @e[tag=zb.fiend,limit=1] run return run function zb:every/4_pets", "scoreboard players add #blow zb.t 1", "execute if score #blow zb.t matches 5.. run scoreboard players set #blow zb.t 0", "execute as @e[tag=zb.fiend,tag=!zb.sleep] at @s run function zb:foe/look", "function zb:every/4_pets"])
    f["every/4_pets"] = "\n".join([
                            "execute if score #beat zb.t matches 0 as @e[tag=zb.pet,tag=zb.dressed] at @s run function zb:body/sits"])
    f["every/5"] = beat(5, ["execute as @e[tag=zb.pet] at @s run function zb:pet/pulse", "execute as @e[tag=zb.fiend,tag=!zb.boss] at @s run function zb:foe/think", "execute as @e[tag=zb.boss] at @s run function zb:boss/beat", "function zb:boss/bodies"])
    f["every/10"] = beat(10, ["execute as @e[tag=zb.ice] at @s run function zb:fight/thaw", "execute as @e[tag=zb.pet,tag=!zb.fainted] at @s run function zb:pet/health", "execute as @e[tag=zb.guard,tag=!zb.fainted] at @s run function zb:fight/guard",
                              "execute as @a at @s if entity @e[tag=zb.pet,distance=..26,limit=1] run advancement revoke @s only zb:senses",
                              "execute as @e[tag=zb.boss,tag=!zb.sleep] at @s run function zb:boss/bar", "execute if score #bars zb.t matches 1 unless entity @e[tag=zb.boss,tag=!zb.sleep,limit=1] run function zb:boss/bars_off"])
    f["every/20"] = beat(20, [f"execute as @e[type={'zb' if n in OWN else 'minecraft'}:{n},tag=!zb.pet] if data entity @s Owner at @s run function zb:pet/adopt" for n in NAMES]
                         + ["# a body that nobody has moved for a second has lost its beast", f"execute as @e[{BODY},tag=!zb.held,tag=!zb.bb] at @s run function zb:body/orphan", f"tag @e[{BODY},tag=zb.held,tag=!zb.bb] remove zb.held", "execute as @e[tag=zb.dressed] at @s run function zb:body/crowd",
                            "execute as @e[type=minecraft:marker,tag=zb.lair] at @s run function zb:lair/look"])
    f["every/40"] = beat(40, ["execute as @a run function zb:suit", "# out of a fight its wounds close by themselves", "execute as @e[tag=zb.pet,tag=!zb.hunting,tag=!zb.fainted] run effect give @s minecraft:regeneration 3 1 true",
                              "# a zombie that stays under water would turn into a drowned one, and nobody would see it", "execute as @e[tag=zb.fiend] at @s if block ~ ~1 ~ minecraft:water run data modify entity @s InWaterTime set value 0",
                              "execute as @e[tag=zb.pet] unless score @s zb.ver = #ver zb.t at @s run function zb:pet/renumber"])
    # The game tells about every pressed button in the chat, so its reports are off while a window is open (20 seconds at most).
    f["quiet/on"] = """
schedule function zb:quiet/off 400t replace
execute if score #told zb.t matches 1 run return 0
execute store result score #rule zb.t run gamerule minecraft:send_command_feedback
execute if score #rule zb.t matches 0 run return 0
scoreboard players set #told zb.t 1
gamerule minecraft:send_command_feedback false
"""
    f["quiet/off"] = """
execute unless score #told zb.t matches 1 run return 0
gamerule minecraft:send_command_feedback true
scoreboard players set #told zb.t 0
"""
    f["new_id"] = """
scoreboard players add #next zb.id 1
scoreboard players operation @s zb.id = #next zb.id
"""
    # ---- the body that is seen
    # A beast and its body share one of eight places (zb.k<kind>_<place> on the beast, zb.b<kind>_<place> on the body): the
    # nearest body of its kind and place is its own. Beasts of a kind that stand together have different places; the ninth of
    # a crowd has none and looks for the number both share, which is dearer. So does one that has just been moved far away.
    for k, n in BODIES:
        f[f"body/tick_{k}"] = "\n".join(["execute unless entity @s[tag=zb.dressed] run return run function zb:body/dress"]
                                        + [f"execute if entity @s[tag=zb.k{k}_{q}] as @n[type=minecraft:item_display,tag=zb.b{k}_{q},distance=..5] run return run function zb:body/follow" for q in range(PLACES)] + ["function zb:body/lost"])
    f["body/dress"] = "\n".join(["execute if entity @s[type=zb:shardling] if function zb:foe/shallow run return run function zb:foe/away", "effect give @s minecraft:invisibility infinite 0 true", "execute unless score @s zb.id matches 1.. run function zb:new_id"]
                                + [f"execute if entity @s[type=zb:{n}] run scoreboard players set @s zb.kind {k}" for k, n in BODIES]
                                + ["execute unless score @s zb.lvl matches 1.. run scoreboard players set @s zb.lvl 1", "scoreboard players add @s zb.stage 0", "execute store result score #age zb.t run data get entity @s Age", "execute if score #age zb.t matches ..-1 run tag @s add zb.cub", "tag @s add zb.dressed",
                                   "scoreboard players set @s zb.spot -1", "function zb:body/lost", "function zb:body/crowd", f"execute if score @s zb.kind matches {foes.FIRST}.. run function zb:foe/dress"])
    f["body/crowd"] = """
execute store result storage zb:t k int 1 run scoreboard players get @s zb.kind
execute store result storage zb:t s int 1 run scoreboard players get @s zb.spot
execute if score @s zb.spot matches -1 run return run function zb:body/place
function zb:body/crowd_m with storage zb:t
"""
    f["body/crowd_m"] = "$execute if entity @e[tag=zb.k$(k)_$(s),distance=0.01..9,limit=1] run function zb:body/place"
    f["body/place"] = """
scoreboard players operation #id zb.t = @s zb.id
function zb:body/unplace with storage zb:t
scoreboard players set #try zb.t 0
function zb:body/try
"""
    f["body/unplace"] = f"$tag @s remove zb.k$(k)_$(s)\n$execute as @e[{BODY},tag=zb.b$(k)_$(s)] if score @s zb.id = #id zb.t run tag @s remove zb.b$(k)_$(s)"
    f["body/try"] = f"""
execute if score #try zb.t matches {PLACES}.. run return run scoreboard players set @s zb.spot -1
scoreboard players add #try zb.t 1
scoreboard players add @s zb.spot 1
execute if score @s zb.spot matches {PLACES}.. run scoreboard players set @s zb.spot 0
execute store result storage zb:t s int 1 run scoreboard players get @s zb.spot
function zb:body/try_m with storage zb:t
"""
    f["body/try_m"] = f"""
$execute if entity @e[tag=zb.k$(k)_$(s),distance=..24,limit=1] run return run function zb:body/try
$tag @s add zb.k$(k)_$(s)
$execute as @e[{BODY}] if score @s zb.id = #id zb.t run tag @s add zb.b$(k)_$(s)
"""
    f["body/follow"] = """
tag @s[tag=!zb.held] add zb.held
execute if entity @s[distance=..0.04,tag=!zb.walk] run return run tp @s ~ ~ ~ ~ 0
execute if entity @s[distance=..0.04] run function zb:body/stand
execute if entity @s[distance=0.04..,tag=!zb.walk,tag=!zb.posed] run tag @s add zb.walk
execute if entity @s[distance=0.18..,tag=zb.walk,tag=!zb.run] run tag @s add zb.run
execute if entity @s[distance=..0.15,tag=zb.run] run tag @s remove zb.run
tp @s ~ ~ ~ ~ 0
"""
    f["body/stand"] = f"""
tag @s remove zb.walk
tag @s remove zb.run
data modify entity @s {CMD}.floats[0] set value 0f
"""
    f["body/lost"] = f"""
scoreboard players operation #id zb.t = @s zb.id
scoreboard players set #some zb.t 0
execute as @e[{BODY}] if score @s zb.id = #id zb.t run function zb:body/found
execute if score #some zb.t matches 0 run function zb:body/make
scoreboard players set #some zb.t 0
"""
    f["body/found"] = """
scoreboard players set #some zb.t 1
function zb:body/follow
"""
    boss = lambda n: n in foes.BOSSES
    extra = lambda n: ',"zb.bb"' if boss(n) else ""
    lit = lambda n: "brightness:{sky:15,block:9}," if boss(n) else ""  # a boss is seen in the shade of its hall and at night
    f["body/make"] = "\n".join(
        [f'execute if score @s zb.kind matches {k} run summon minecraft:item_display ~ ~ ~ {{Tags:["zb.body","zb.held","zb.new"{extra(n)}],{lit(n)}teleport_duration:2,interpolation_duration:18,view_range:{1.8 if boss(n) else 0.9}f,shadow_radius:{1.7 if boss(n) else 0.6}f,shadow_strength:0.9f,item_display:"none",'
         f'item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"zb:{"beast" if n in OWN else "foe"}/{n}","minecraft:custom_model_data":{{floats:[0f,0f],colors:[16777215]}}}}}}}}' for k, n in BODIES]
        + ["scoreboard players operation @e[type=minecraft:item_display,tag=zb.new] zb.id = @s zb.id", "scoreboard players operation @e[type=minecraft:item_display,tag=zb.new,tag=zb.bb] zb.den = @s zb.den", "scoreboard players operation #s zb.t = @s zb.id", "scoreboard players operation #s zb.t %= #2 zb.t", "execute if score #s zb.t matches 1 run tag @e[type=minecraft:item_display,tag=zb.new] add zb.odd",
           "tag @e[type=minecraft:item_display,tag=zb.new] remove zb.new", "function zb:body/measure",
           "# a beast that had a place gives it to the new body", "execute if score @s zb.spot matches 0.. run function zb:body/renew"])
    f["body/renew"] = """
execute store result storage zb:t k int 1 run scoreboard players get @s zb.kind
execute store result storage zb:t s int 1 run scoreboard players get @s zb.spot
function zb:body/renew_m with storage zb:t
"""
    f["body/renew_m"] = f"$execute as @e[{BODY}] if score @s zb.id = #id zb.t run tag @s add zb.b$(k)_$(s)"
    f["body/measure"] = "\n".join(["scoreboard players operation #l zb.t = @s zb.lvl", "scoreboard players remove #l zb.t 1", "scoreboard players set #size zb.t 0", "scoreboard players set #c zb.t 0"]
                                  + [f"execute if score @s zb.kind matches {i + 1} run scoreboard players set #size zb.t {round(KIND[n]['size'] / bodies.FIT)}\nexecute if score @s zb.kind matches {i + 1} run scoreboard players set #c zb.t {round(KIND[n]['grow'] / bodies.FIT)}" for i, n in enumerate(OWN)]
                                  + [f"execute if score @s zb.kind matches {foes.KIND[n]} run scoreboard players set #size zb.t {round(foes.scale(n) * 1000)}" for n in foes.NAMES]
                                  + ["scoreboard players operation #c zb.t *= #l zb.t", "scoreboard players operation #size zb.t += #c zb.t", "execute if entity @s[tag=zb.cub] run scoreboard players operation #size zb.t /= #2 zb.t", "scoreboard players operation #stage zb.t = @s zb.stage", "scoreboard players operation #id zb.t = @s zb.id",
                                     f"execute as @e[{BODY}] if score @s zb.id = #id zb.t run function zb:body/size"])
    f["body/size"] = f"""
execute store result storage zb:t s double 0.001 run scoreboard players get #size zb.t
execute store result storage zb:t y double 0.0005 run scoreboard players get #size zb.t
execute store result entity @s {CMD}.floats[1] float 1 run scoreboard players get #stage zb.t
function zb:body/size_m with storage zb:t
"""
    f["body/size_m"] = "$data merge entity @s {start_interpolation:0,transformation:{translation:[0f,$(y)f,0f],scale:[$(s)f,$(s)f,$(s)f]}}"
    f["body/orphan"] = """
particle minecraft:poof ~ ~.6 ~ .4 .4 .4 .02 16
kill @s
"""
    # ---- how it holds itself: sits, bites, digs, is hurt
    f["body/look"] = """
execute if entity @s[tag=zb.cub] run function zb:body/grow
execute on target run scoreboard players set #some zb.t 1
execute on attacker run scoreboard players set #some zb.t 1
execute if entity @s[tag=zb.busy] run scoreboard players set #some zb.t 1
execute if entity @s[tag=zb.dig] run scoreboard players set #some zb.t 1
execute if score #some zb.t matches 1 run function zb:body/pose
"""
    f["body/sits"] = """
execute store result score #sit zb.t run data get entity @s Sitting
execute if score #sit zb.t matches 1 if entity @s[tag=!zb.sits] run function zb:body/pose
execute if score #sit zb.t matches 0 if entity @s[tag=zb.sits] run function zb:body/pose
"""
    f["body/grow"] = """
execute store result score #age zb.t run data get entity @s Age
execute if score #age zb.t matches ..-1 run return 0
tag @s remove zb.cub
function zb:body/measure
"""
    f["body/pose"] = f"""
scoreboard players set #some zb.t 0
scoreboard players set #pose zb.t 0
scoreboard players set #hurt zb.t 0
execute store result score #sit zb.t run data get entity @s Sitting
execute store result score #h zb.t run data get entity @s HurtTime
execute if score #h zb.t matches 1.. run scoreboard players set #hurt zb.t 1
execute if entity @s[tag=zb.dig] run scoreboard players set #pose zb.t 3
execute if score #pose zb.t matches 0 on target if entity @s[distance=..3.4] run scoreboard players set #pose zb.t 2
execute if score #sit zb.t matches 1 run scoreboard players set #pose zb.t 1
tag @s remove zb.sits
execute if score #pose zb.t matches 1 run tag @s add zb.sits
tag @s remove zb.busy
execute if score #pose zb.t matches 2..3 run tag @s add zb.busy
execute if score #hurt zb.t matches 1 run tag @s add zb.busy
scoreboard players set #f zb.t 0
execute if score #pose zb.t matches 1 run scoreboard players set #f zb.t 9
execute if score #pose zb.t matches 2 run scoreboard players set #f zb.t 10
execute if score #pose zb.t matches 3 run scoreboard players set #f zb.t 12
execute if score #pose zb.t matches 2..3 run scoreboard players operation #f zb.t += #beat zb.t
scoreboard players operation #id zb.t = @s zb.id
execute as @e[{BODY},distance=..7] if score @s zb.id = #id zb.t run function zb:body/hold
"""
    f["body/hold"] = f"""
execute if score #pose zb.t matches 1.. run function zb:body/still
execute if score #pose zb.t matches 0 if entity @s[tag=zb.posed] run function zb:body/free
execute if score #hurt zb.t matches 1 if entity @s[tag=!zb.red] run data modify entity @s {CMD}.colors[0] set value 16740464
execute if score #hurt zb.t matches 0 if entity @s[tag=zb.red] run data modify entity @s {CMD}.colors[0] set value 16777215
execute if score #hurt zb.t matches 1 run tag @s add zb.red
execute if score #hurt zb.t matches 0 run tag @s remove zb.red
"""
    f["body/still"] = f"""
tag @s add zb.posed
tag @s remove zb.walk
tag @s remove zb.run
execute store result entity @s {CMD}.floats[0] float 1 run scoreboard players get #f zb.t
"""
    f["body/free"] = f"""
tag @s remove zb.posed
data modify entity @s {CMD}.floats[0] set value 0f
"""
    # ---- a pet's life
    f["pet/adopt"] = "\n".join(["tag @s add zb.pet", "execute unless score @s zb.id matches 1.. run function zb:new_id"]
                               + [f"execute if entity @s[type=minecraft:{n}] run scoreboard players set @s zb.kind {NAMES.index(n) + 1}" for n in ("wolf", "cat", "parrot")]
                               + ["execute unless score @s zb.lvl matches 1.. run scoreboard players set @s zb.lvl 1"] + [f"scoreboard players set @s zb.{s} 0" for s in "xp str vit dig mode rare cd hunt prey faint gcd job si wait quiet stage".split()]
                               + ["scoreboard players set @s zb.pts 1", "execute store result score #sit zb.t run data get entity @s Sitting", "execute if score @s zb.kind matches 6.. if score #sit zb.t matches 1 run scoreboard players set @s zb.mode 1",
                                  "function zb:pet/need", "function zb:pet/apply", "function zb:pet/heal", "function zb:pet/obey", "function zb:pet/name", "particle minecraft:heart ~ ~1 ~ .5 .4 .5 0 8", "playsound minecraft:entity.player.levelup neutral @a[distance=..16] ~ ~ ~ .6 1.6",
                                  "execute on owner run function zb:pet/welcome"])
    f["pet/welcome"] = f"""
execute unless entity @s[tag=zb.whistle] run give @s zb:whistle
tag @s add zb.whistle
tellraw @s {t("say.tamed", NAME)}
"""
    f["pet/need"] = """
scoreboard players operation @s zb.need = @s zb.lvl
scoreboard players operation @s zb.need *= #10 zb.t
scoreboard players add @s zb.need 20
"""
    base = lambda key: [f"execute if score @s zb.kind matches {i + 1} run scoreboard players set #{key} zb.t {KIND[n][key]}" for i, n in enumerate(NAMES)]
    count = places()[1]
    f["pet/apply"] = "\n".join(
        ["scoreboard players operation #l zb.t = @s zb.lvl", "scoreboard players remove #l zb.t 1"] + base("hp") + base("dmg") + base("speed")
        + ["# health: 3 a level and 6 a point", "scoreboard players operation #c zb.t = #l zb.t", "scoreboard players operation #c zb.t *= #3 zb.t", "scoreboard players operation #hp zb.t += #c zb.t", "scoreboard players operation #c zb.t = @s zb.vit", "scoreboard players operation #c zb.t *= #6 zb.t", "scoreboard players operation #hp zb.t += #c zb.t",
           "# damage: 0.4 a level and 1.2 a point", "scoreboard players operation #c zb.t = #l zb.t", "scoreboard players operation #c zb.t *= #4 zb.t", "scoreboard players operation #dmg zb.t += #c zb.t", "scoreboard players operation #c zb.t = @s zb.str", "scoreboard players operation #c zb.t *= #12 zb.t", "scoreboard players operation #dmg zb.t += #c zb.t",
           "scoreboard players operation #c zb.t = #l zb.t", "scoreboard players operation #c zb.t *= #2 zb.t", "scoreboard players operation #speed zb.t += #c zb.t",
           "# steel, then gold", "scoreboard players set @s zb.stage 0", f"execute if score @s zb.lvl matches {STAGES[0]}.. run scoreboard players set @s zb.stage 1", f"execute if score @s zb.lvl matches {STAGES[1]}.. run scoreboard players set @s zb.stage 2",
           "effect clear @s minecraft:resistance", "execute if score @s zb.kind matches ..5 if score @s zb.stage matches 1 run effect give @s minecraft:resistance infinite 0 true", "execute if score @s zb.kind matches ..5 if score @s zb.stage matches 2 run effect give @s minecraft:resistance infinite 1 true",
           "# below a fifth of its health it lies down instead of dying", "scoreboard players operation @s zb.low = #hp zb.t", "scoreboard players operation @s zb.low *= #2 zb.t",
           "# mining: how hard, how far, how fast, how much", "scoreboard players operation #m zb.t = @s zb.dig", "scoreboard players operation #m zb.t *= #2 zb.t", "scoreboard players operation #m zb.t += @s zb.lvl", "execute if score @s zb.kind matches 1 run scoreboard players add #m zb.t 6",
           "scoreboard players set @s zb.tier 1", "execute if score #m zb.t matches 5.. run scoreboard players set @s zb.tier 2", "execute if score #m zb.t matches 12.. run scoreboard players set @s zb.tier 3"]
        + [f"execute if score #m zb.t matches {lo}.. run scoreboard players set @s zb.reach {count[i]}" for i, lo in enumerate((0, 5, 10, 16, 24))]
        + ["scoreboard players set @s zb.dt 26", "scoreboard players operation @s zb.dt -= #m zb.t", "execute if score @s zb.dt matches ..4 run scoreboard players set @s zb.dt 5", "scoreboard players set @s zb.luck 0", "execute if score @s zb.dig matches 3.. run scoreboard players set @s zb.luck 1", "execute if score @s zb.dig matches 6.. run scoreboard players set @s zb.luck 2",
           "execute if score @s zb.dig matches 9.. run scoreboard players set @s zb.luck 3", "execute if score @s zb.kind matches 1 if score @s zb.stage matches 1.. if score @s zb.luck matches ..2 run scoreboard players add @s zb.luck 1",
           "# the game keeps a tamed wolf's own health at 40 whatever is written there, so the rest is an addition to it", "scoreboard players remove #hp zb.t 40", "execute if score @s zb.kind matches 7 run scoreboard players add #hp zb.t 30", "execute if score @s zb.kind matches 8 run scoreboard players add #hp zb.t 34",
           "execute store result storage zb:t hp int 1 run scoreboard players get #hp zb.t", "execute store result storage zb:t dmg double 0.1 run scoreboard players get #dmg zb.t", "execute store result storage zb:t speed double 0.001 run scoreboard players get #speed zb.t", "function zb:pet/apply_m with storage zb:t", "execute if score @s zb.kind matches ..5 run function zb:body/measure"])
    f["pet/apply_m"] = """
attribute @s minecraft:max_health modifier remove zb:level
$attribute @s minecraft:max_health modifier add zb:level $(hp) add_value
$attribute @s minecraft:attack_damage base set $(dmg)
$attribute @s minecraft:movement_speed base set $(speed)
"""
    f["pet/renumber"] = """
scoreboard players operation @s zb.ver = #ver zb.t
function zb:pet/need
function zb:pet/apply
"""
    f["pet/heal"] = """
# a new greatest health counts from the next tick on
tag @s add zb.heal
scoreboard players operation @s zb.heal = #now zb.t
"""
    f["pet/healing"] = """
execute unless score @s zb.heal < #now zb.t run return 0
tag @s remove zb.heal
execute store result entity @s Health float 1 run attribute @s minecraft:max_health get 1
"""
    f["pet/name"] = """
execute store result storage zb:t k int 1 run scoreboard players get @s zb.kind
function zb:pet/name_m with storage zb:t
execute if data entity @s CustomName{} run return run data modify storage zb:w name set from entity @s CustomName
execute if data entity @s CustomName run data modify storage zb:w name set value {text:""}
execute if data entity @s CustomName run data modify storage zb:w name.text set from entity @s CustomName
"""
    f["pet/name_m"] = "$data modify storage zb:w name set from storage zb:k name[$(k)]"
    f["pet/is_mine"] = """
execute on owner if entity @s[tag=zb.me] run return 1
return fail
"""
    f["pet/obey"] = """
tag @s remove zb.guard
tag @s remove zb.miner
execute if score @s zb.mode matches 2 run tag @s add zb.guard
execute if score @s zb.mode matches 3 run tag @s add zb.miner
execute unless score @s zb.mode matches 3 if entity @s[tag=zb.dig] run function zb:mine/stop
execute if score @s zb.mode matches 1 run data modify entity @s Sitting set value 1b
execute unless score @s zb.mode matches 1 run data modify entity @s Sitting set value 0b
"""
    f["pet/pulse"] = """
execute if entity @s[tag=zb.heal] run function zb:pet/healing
execute if entity @s[tag=zb.fainted] run return run function zb:pet/fainted
execute if entity @s[tag=zb.dig] run return 0
execute on target run scoreboard players set #some zb.t 1
execute if entity @s[tag=zb.hunting] run scoreboard players set #some zb.t 1
execute if score #some zb.t matches 1 run function zb:fight/look
"""
    f["pet/health"] = """
execute store result score #h zb.t run data get entity @s Health 10
execute unless score #h zb.t < @s zb.low run return fail
execute if entity @s[tag=zb.heal] run return fail
function zb:pet/faint
return 1
"""
    f["pet/gain"] = f"""
scoreboard players operation @s zb.xp += #add zb.t
execute if score @s zb.lvl matches {LAST}.. if score @s zb.xp > @s zb.need run scoreboard players operation @s zb.xp = @s zb.need
execute if score @s zb.lvl matches ..{LAST - 1} if score @s zb.xp >= @s zb.need run function zb:pet/level_up
"""
    f["pet/level_up"] = f"""
scoreboard players operation @s zb.xp -= @s zb.need
scoreboard players add @s zb.lvl 1
scoreboard players add @s zb.pts 1
function zb:pet/need
function zb:pet/apply
function zb:pet/heal
function zb:pet/name
scoreboard players operation #lvl zb.t = @s zb.lvl
particle minecraft:totem_of_undying ~ ~.8 ~ .5 .5 .5 .25 40
playsound minecraft:entity.player.levelup neutral @a[distance=..24] ~ ~ ~ 1 1.2
execute on owner run tellraw @s {t("say.level", NAME, score("#lvl"), color='"gold"')}
execute if score @s zb.kind matches ..5 if score @s zb.lvl matches {STAGES[0]} on owner run tellraw @s {t("say.steel", NAME, color='"gray"')}
execute if score @s zb.kind matches ..5 if score @s zb.lvl matches {STAGES[1]} on owner run tellraw @s {t("say.gold", NAME, color='"yellow"')}
execute if score @s zb.lvl matches ..{LAST - 1} if score @s zb.xp >= @s zb.need run function zb:pet/level_up
"""
    f["pet/faint"] = f"""
tag @s add zb.fainted
scoreboard players operation @s zb.faint = #now zb.t
scoreboard players add @s zb.faint 300
scoreboard players set @s zb.hunt 0
scoreboard players set @s zb.prey 0
tag @s remove zb.hunting
data merge entity @s {{Invulnerable:1b,Sitting:1b,Fire:0s}}
effect give @s minecraft:regeneration 15 2 true
function zb:pet/name
particle minecraft:smoke ~ ~.6 ~ .4 .3 .4 .02 20
playsound minecraft:entity.wolf.whine neutral @a[distance=..24] ~ ~ ~ 1 .8
execute on owner run tellraw @s {t("say.faint", NAME, color='"red"')}
"""
    f["pet/fainted"] = """
particle minecraft:happy_villager ~ ~.8 ~ .4 .3 .4 0 1
execute if score @s zb.faint <= #now zb.t run function zb:pet/rise
"""
    f["pet/rise"] = f"""
tag @s remove zb.fainted
data modify entity @s Invulnerable set value 0b
function zb:pet/obey
function zb:pet/name
execute on owner run title @s actionbar {t("say.rise", NAME, color='"green"')}
"""
    f["pet/come"] = f"""
execute if entity @s[tag=zb.dig] run function zb:mine/stop
tp @s @a[tag=zb.me,limit=1]
execute at @s run particle minecraft:poof ~ ~.5 ~ .3 .3 .3 .02 12
execute at @s run playsound minecraft:entity.fox.teleport neutral @a[distance=..16] ~ ~ ~ .7 1.3
"""
    # ---- fights
    # Commands of Horizon know no entity tags of a mod, so a foe is told by whom it hunts: a player or one of the pets. And a
    # function of the tick is not told that a mob hunts a player; the reward of an advancement, which runs as the player, is.
    f["senses"] = """
tag @e[tag=zb.hunter,distance=..48] remove zb.hunter
execute as @e[distance=..22,type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,tag=!zb.pet] if function zb:senses/hunts run tag @s add zb.hunter
tag @e[tag=zb.boss,tag=!zb.sleep,distance=..32] add zb.hunter
"""
    f["senses/hunts"] = """
execute on target if entity @s[type=minecraft:player] run return 1
execute on target if entity @s[tag=zb.pet] run return 1
return fail
"""
    f["fight/guard"] = """
execute if score @s zb.gcd > #now zb.t run return 0
execute on target run return 0
execute on owner at @s run tag @e[tag=zb.hunter,distance=..18,type=!minecraft:creeper] add zb.foe
execute if entity @e[tag=zb.foe,distance=..26,limit=1] run function zb:fight/attack
tag @e[tag=zb.foe] remove zb.foe
"""
    f["fight/around"] = """
tag @e[tag=zb.hunter,distance=..7] add zb.foe
execute on target run tag @s add zb.foe
"""
    f["fight/attack"] = """
scoreboard players operation @s zb.gcd = #now zb.t
scoreboard players add @s zb.gcd 15
data modify entity @s Silent set value 1b
damage @s 0.01 minecraft:mob_attack by @n[tag=zb.foe]
data merge entity @s {Silent:0b,HurtTime:0s}
"""
    f["fight/look"] = """
scoreboard players set #some zb.t 0
execute if function zb:pet/health run return 0
scoreboard players set #prey zb.t 0
scoreboard players set #reach zb.t 0
execute on target if entity @s[type=!minecraft:player] run function zb:fight/prey
execute if entity @s[tag=zb.hunting] unless score #prey zb.t = @s zb.prey run function zb:fight/over
execute if score #prey zb.t matches 0 run return 0
tag @s add zb.hunting
scoreboard players operation @s zb.prey = #prey zb.t
scoreboard players operation @s zb.hunt = #worth zb.t
execute if score #reach zb.t matches 1 unless score @s zb.cd > #now zb.t run function zb:fight/gift
"""
    f["fight/prey"] = """
execute unless score @s zb.id matches 1.. run function zb:new_id
tag @s add zb.prey
scoreboard players operation #prey zb.t = @s zb.id
execute store result score #worth zb.t run attribute @s minecraft:max_health get 1
execute if entity @s[distance=..4] run scoreboard players set #reach zb.t 1
"""
    f["fight/over"] = """
scoreboard players operation #was zb.t = @s zb.prey
scoreboard players set #alive zb.t 0
execute as @e[tag=zb.prey] if score @s zb.id = #was zb.t run scoreboard players set #alive zb.t 1
execute if score #alive zb.t matches 0 run function zb:fight/won
tag @s remove zb.hunting
scoreboard players set @s zb.hunt 0
scoreboard players set @s zb.prey 0
"""
    f["fight/won"] = """
scoreboard players operation #add zb.t = @s zb.hunt
scoreboard players operation #add zb.t /= #4 zb.t
scoreboard players add #add zb.t 4
execute if score #add zb.t matches 60.. run scoreboard players set #add zb.t 60
function zb:pet/gain
function zb:pet/tell
"""
    f["pet/tell"] = f"""
function zb:pet/name
scoreboard players operation #x zb.t = @s zb.xp
scoreboard players operation #n zb.t = @s zb.need
execute on owner run title @s actionbar {t("say.dug", NAME, score("#add"), score("#x"), score("#n"), color='"aqua"')}
"""
    f["fight/gift"] = "\n".join(["scoreboard players operation @s zb.cd = #now zb.t", "scoreboard players add @s zb.cd 80", "scoreboard players operation @s zb.cd -= @s zb.lvl", "tag @s add zb.fighter",
                                 "# half as strong again as its bite: a foe just bitten feels only what a new blow has over the last one", "execute store result storage zb:t blow double 0.1 run attribute @s minecraft:attack_damage get 15", "execute if score @s zb.kind matches 5 store result storage zb:t blow double 0.1 run attribute @s minecraft:attack_damage get 12"]
                                + [f"execute if score @s zb.kind matches {i} run function zb:fight/gift_{i}" for i in range(1, 7)] + ["tag @s remove zb.fighter"])
    f["fight/gift_1"] = """
function zb:fight/around
execute as @e[tag=zb.foe,distance=..4.5] run function zb:fight/slam with storage zb:t
tag @e[tag=zb.foe] remove zb.foe
particle minecraft:block{block_state:"minecraft:deepslate"} ~ ~.2 ~ 1.4 .1 1.4 .1 60
playsound minecraft:block.deepslate.break neutral @a[distance=..16] ~ ~ ~ 1.4 .6
"""
    f["fight/slam"] = "$damage @s $(blow) minecraft:mob_attack by @n[tag=zb.fighter]"
    f["fight/gift_2"] = """
execute on target run data modify entity @s Fire set value 120s
execute on target at @s run particle minecraft:flame ~ ~.8 ~ .3 .5 .3 .05 30
playsound minecraft:item.firecharge.use neutral @a[distance=..16] ~ ~ ~ .8 1
"""
    f["fight/gift_3"] = """
execute on target at @s run function zb:fight/freeze
playsound minecraft:block.glass.break neutral @a[distance=..16] ~ ~ ~ .8 1.5
"""
    f["fight/freeze"] = """
particle minecraft:snowflake ~ ~.8 ~ .3 .5 .3 .05 40
effect give @s minecraft:slowness 5 2
execute if entity @s[tag=zb.boss] run return 0
execute if data entity @s {NoAI:1b} run return 0
tag @s add zb.ice
scoreboard players operation @s zb.faint = #now zb.t
scoreboard players add @s zb.faint 40
particle minecraft:block{block_state:"minecraft:ice"} ~ ~.9 ~ .35 .6 .35 0 24
data merge entity @s {NoAI:1b,TicksFrozen:200}
"""
    f["fight/thaw"] = """
execute if score @s zb.faint > #now zb.t run return run particle minecraft:snowflake ~ ~.9 ~ .3 .6 .3 .01 4
tag @s remove zb.ice
data modify entity @s NoAI set value 0b
"""
    f["fight/gift_4"] = """
effect give @s minecraft:regeneration 5 1 true
execute on owner if entity @s[distance=..14] run effect give @s minecraft:regeneration 5 1
execute on owner if entity @s[distance=..14] at @s run particle minecraft:happy_villager ~ ~1 ~ .4 .6 .4 0 12
execute on target run effect give @s minecraft:poison 4 0
playsound minecraft:block.azalea_leaves.place neutral @a[distance=..16] ~ ~ ~ 1.2 .8
"""
    f["fight/gift_5"] = """
function zb:fight/around
execute as @e[tag=zb.foe,distance=..8,sort=nearest,limit=4] at @s run function zb:fight/spark with storage zb:t
tag @e[tag=zb.foe] remove zb.foe
playsound minecraft:entity.lightning_bolt.impact neutral @a[distance=..16] ~ ~ ~ .5 1.7
"""
    f["fight/spark"] = "particle minecraft:electric_spark ~ ~1 ~ .3 .7 .3 .4 30\n$damage @s $(blow) minecraft:lightning_bolt by @n[tag=zb.fighter]"
    f["fight/gift_6"] = """
effect give @s minecraft:strength 6 0
playsound minecraft:entity.wolf.growl neutral @a[distance=..16] ~ ~ ~ 1 .8
"""
    # ---- mining
    f["mine/all"] = """
scoreboard players set #budget zb.t 1
execute as @e[tag=zb.miner,tag=!zb.fainted] at @s run function zb:mine/tick
"""
    f["mine/tick"] = """
execute if score @s zb.job matches 0 if score @s zb.wait > #now zb.t run return 0
scoreboard players operation #id zb.t = @s zb.id
scoreboard players set #near zb.t 0
execute on owner if entity @s[distance=..34] run scoreboard players set #near zb.t 1
execute if score #near zb.t matches 0 run return run execute if entity @s[tag=zb.dig] run function zb:mine/stop
execute if score @s zb.job matches 0 run return run function zb:mine/search
execute on owner run tag @s add zb.own
execute if score @s zb.job matches 1 run function zb:mine/go
execute if score @s zb.job matches 2 run function zb:mine/dig
execute if score @s zb.job matches 3 run function zb:mine/home
tag @a[tag=zb.own] remove zb.own
"""
    f["mine/search"] = """
execute if score #budget zb.t matches ..0 run return 0
scoreboard players remove #budget zb.t 1
scoreboard players operation #i zb.t = @s zb.si
scoreboard players operation #tier zb.t = @s zb.tier
scoreboard players operation #rare zb.t = @s zb.rare
scoreboard players set #found zb.t 0
execute on owner at @s align xyz run function zb:mine/scan
execute if score #found zb.t matches 1 run return run function zb:mine/start
scoreboard players add @s zb.si 1
execute if score @s zb.si >= @s zb.reach run function zb:mine/nothing
"""
    spots, _ = places()
    parts = [spots[i:i + STEP] for i in range(0, len(spots), STEP)]
    f["mine/scan"] = "\n".join(f"execute if score #i zb.t matches {i} run return run function zb:mine/scan/{i}" for i in range(len(parts)))
    for i, part in enumerate(parts):
        f[f"mine/scan/{i}"] = "\n".join(f"execute if block {at(x)} {at(y)} {at(z)} #minecraft:ores positioned {at(x)} {at(y)} {at(z)} if function zb:mine/want run return run function zb:mine/mark" for x, y, z in part)
    f["mine/want"] = """
scoreboard players set #w zb.t 1
execute if block ~ ~ ~ #minecraft:needs_iron_tool run scoreboard players set #w zb.t 2
execute if block ~ ~ ~ #minecraft:needs_diamond_tool run scoreboard players set #w zb.t 3
execute if score #w zb.t > #tier zb.t run return fail
execute if score #rare zb.t matches 1 if score #w zb.t matches 1 run return fail
execute if score #rare zb.t matches 1 if block ~ ~ ~ #minecraft:redstone_ores run return fail
execute align xyz positioned ~.5 ~.5 ~.5 if entity @e[type=minecraft:marker,tag=zb.goal,distance=..0.5,limit=1] run return fail
return 1
"""
    f["mine/mark"] = """
summon minecraft:marker ~.5 ~.5 ~.5 {Tags:["zb.goal","zb.new"]}
scoreboard players operation @e[type=minecraft:marker,tag=zb.new] zb.id = #id zb.t
tag @e[type=minecraft:marker,tag=zb.new] remove zb.new
scoreboard players set #found zb.t 1
"""
    f["mine/start"] = """
scoreboard players set @s zb.si 0
scoreboard players set @s zb.quiet 0
scoreboard players set @s zb.job 1
execute if entity @s[tag=zb.dig] run return 0
tag @s add zb.dig
data merge entity @s {NoAI:1b,Invulnerable:1b,Sitting:0b}
"""
    f["mine/nothing"] = f"""
scoreboard players set @s zb.si 0
execute if entity @s[tag=zb.dig] run return run scoreboard players set @s zb.job 3
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 60
execute if score @s zb.quiet matches 1 run return 0
scoreboard players set @s zb.quiet 1
function zb:pet/name
execute on owner run title @s actionbar {t("say.none", NAME, color='"gray"')}
"""
    f["mine/go"] = """
execute as @e[type=minecraft:marker,tag=zb.goal,distance=..60] if score @s zb.id = #id zb.t run tag @s add zb.aim
execute unless entity @e[type=minecraft:marker,tag=zb.aim,limit=1] run return run scoreboard players set @s zb.job 0
execute if entity @e[type=minecraft:marker,tag=zb.aim,distance=..1.3] run function zb:mine/reach
execute if score @s zb.job matches 1 run tp @s ~ ~ ~ facing entity @n[type=minecraft:marker,tag=zb.aim]
execute if score @s zb.job matches 1 at @s run tp @s ^ ^ ^.45
execute if score @s zb.job matches 1 at @s unless block ~ ~ ~ #minecraft:replaceable run function zb:mine/dust
tag @e[type=minecraft:marker,tag=zb.aim] remove zb.aim
"""
    f["mine/reach"] = """
scoreboard players set @s zb.job 2
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players operation @s zb.wait += @s zb.dt
"""
    f["mine/dust"] = """
particle minecraft:block{block_state:"minecraft:stone"} ~ ~.4 ~ .3 .3 .3 0 5
scoreboard players operation #p zb.t = #now zb.t
scoreboard players operation #p zb.t %= #5 zb.t
execute if score #p zb.t matches 0 run playsound minecraft:block.gravel.break block @a[distance=..14] ~ ~ ~ .5 .7
"""
    f["mine/dig"] = """
scoreboard players operation #p zb.t = #now zb.t
scoreboard players operation #p zb.t %= #4 zb.t
execute if score #p zb.t matches 0 run playsound minecraft:block.stone.hit block @a[distance=..14] ~ ~ ~ .8 .8
execute if score #p zb.t matches 0 run particle minecraft:block{block_state:"minecraft:stone"} ~ ~.5 ~ .4 .4 .4 0 6
execute if score @s zb.wait <= #now zb.t run function zb:mine/take
"""
    f["mine/take"] = """
scoreboard players operation #luck zb.t = @s zb.luck
scoreboard players operation #tier zb.t = @s zb.tier
scoreboard players operation #rare zb.t = @s zb.rare
scoreboard players set #add zb.t 0
scoreboard players set #more zb.t 0
execute as @e[type=minecraft:marker,tag=zb.goal,distance=..4] if score @s zb.id = #id zb.t at @s run function zb:mine/ore
scoreboard players set @s zb.job 0
execute if score #more zb.t matches 1 run scoreboard players set @s zb.job 1
execute if score #add zb.t matches 1.. run function zb:pet/gain
execute if score #add zb.t matches 1.. run function zb:pet/tell
"""
    f["mine/ore"] = """
execute if block ~ ~ ~ #minecraft:ores run function zb:mine/ore_take
execute if entity @a[tag=zb.own,distance=..22] run function zb:mine/vein
execute if score #more zb.t matches 0 run kill @s
"""
    f["mine/ore_take"] = "\n".join(["scoreboard players set #add zb.t 2", "execute if block ~ ~ ~ #minecraft:needs_iron_tool run scoreboard players set #add zb.t 5", "execute if block ~ ~ ~ #minecraft:needs_diamond_tool run scoreboard players set #add zb.t 9"]
                                   + ["execute if score #luck zb.t matches 0 run loot give @a[tag=zb.own,limit=1] mine ~ ~ ~ minecraft:netherite_pickaxe"]
                                   + [f'execute if score #luck zb.t matches {n} run loot give @a[tag=zb.own,limit=1] mine ~ ~ ~ minecraft:netherite_pickaxe[minecraft:enchantments={{"minecraft:fortune":{n}}}]' for n in (1, 2, 3)]
                                   + ['particle minecraft:block{block_state:"minecraft:stone"} ~ ~ ~ .3 .3 .3 .1 24', "playsound minecraft:block.stone.break block @a[distance=..16] ~ ~ ~ 1 .9", "setblock ~ ~ ~ minecraft:air", "execute as @a[tag=zb.own,limit=1] at @s run playsound minecraft:entity.item.pickup player @s ~ ~ ~ .5 1.4"])
    around = sorted(((x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)), key=lambda p: (abs(p[0]) + abs(p[1]) + abs(p[2]), p))
    f["mine/vein"] = "\n".join(f"execute if block {at(x)} {at(y)} {at(z)} #minecraft:ores positioned {at(x)} {at(y)} {at(z)} if function zb:mine/want run return run function zb:mine/next" for x, y, z in around)
    f["mine/next"] = """
tp @s ~ ~ ~
scoreboard players set #more zb.t 1
"""
    f["mine/home"] = """
tp @s ~ ~ ~ facing entity @a[tag=zb.own,limit=1] feet
execute at @s run tp @s ^ ^ ^.55
execute at @s unless block ~ ~ ~ #minecraft:replaceable run function zb:mine/dust
execute at @s if entity @a[tag=zb.own,distance=..2.4] run function zb:mine/stop
"""
    f["mine/stop"] = """
tag @s remove zb.dig
scoreboard players set @s zb.job 0
scoreboard players set @s zb.si 0
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 30
data merge entity @s {NoAI:0b,Invulnerable:0b,Fire:0s,FallDistance:0f,fall_distance:0d}
scoreboard players operation #mid zb.t = @s zb.id
execute as @e[type=minecraft:marker,tag=zb.goal] if score @s zb.id = #mid zb.t run kill @s
execute on owner run tag @s add zb.to
execute at @s unless block ~ ~ ~ #minecraft:replaceable run tp @s @a[tag=zb.to,limit=1]
tag @a[tag=zb.to] remove zb.to
"""
    # ---- the whistle
    f["whistle/pet"] = """
advancement revoke @s only zb:whistle_pet
execute if score @s zb.cd > #now zb.t run return 0
scoreboard players set #steps zb.t 13
function zb:whistle/use
"""
    f["whistle/air"] = """
advancement revoke @s only zb:whistle_air
execute if score @s zb.cd > #now zb.t run return 0
scoreboard players set #steps zb.t 60
function zb:whistle/use
"""
    f["whistle/use"] = """
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 14
tag @s add zb.me
tag @e[tag=zb.this] remove zb.this
scoreboard players set #k zb.t 0
execute at @s anchored eyes positioned ^ ^ ^ run function zb:whistle/ray
execute if score #steps zb.t matches 60 unless entity @e[tag=zb.this,limit=1] at @s as @e[tag=zb.pet,distance=..64,sort=nearest] run function zb:whistle/near
function zb:whistle/open
tag @e[tag=zb.this] remove zb.this
tag @s remove zb.me
"""
    f["whistle/ray"] = """
scoreboard players add #k zb.t 1
execute positioned ~-.5 ~-.5 ~-.5 run tag @e[tag=zb.pet,dx=0,dy=0,dz=0,sort=nearest,limit=1] add zb.this
execute if entity @e[tag=zb.this,limit=1] run return 1
execute if score #k zb.t < #steps zb.t positioned ^ ^ ^.5 run function zb:whistle/ray
"""
    f["whistle/near"] = """
execute if entity @e[tag=zb.this,limit=1] run return 0
execute if function zb:pet/is_mine run tag @s add zb.this
"""
    f["whistle/open"] = f"""
execute at @s run playsound minecraft:block.note_block.flute player @a[distance=..20] ~ ~ ~ .8 1.8
execute unless entity @e[tag=zb.this,limit=1] if score #steps zb.t matches 60 run return run title @s actionbar {t("say.nobody", color='"gray"')}
execute unless entity @e[tag=zb.this,limit=1] run return 0
scoreboard players set #ok zb.t 0
execute as @e[tag=zb.this,limit=1] if function zb:pet/is_mine run scoreboard players set #ok zb.t 1
execute if score #ok zb.t matches 0 run return run title @s actionbar {t("say.alien", color='"red"')}
execute as @e[tag=zb.this,limit=1] at @s run function zb:pet/obey
function zb:window/open
"""
    # ---- a boss's heart given to a pet, and the map that shows the nearest hall
    f["heart/give"] = """
advancement revoke @s only zb:heart
execute if score @s zb.cd > #now zb.t run return 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 10
tag @s add zb.me
tag @e[tag=zb.this] remove zb.this
scoreboard players set #steps zb.t 13
scoreboard players set #k zb.t 0
execute at @s anchored eyes positioned ^ ^ ^ run function zb:whistle/ray
scoreboard players set #ok zb.t 0
execute as @e[tag=zb.this,limit=1] if function zb:pet/is_mine run scoreboard players set #ok zb.t 1
execute if score #ok zb.t matches 1 run function zb:heart/take
tag @e[tag=zb.this] remove zb.this
tag @s remove zb.me
"""
    f["heart/take"] = "\n".join(["scoreboard players set #ate zb.t 0"] + [f"execute if score #ate zb.t matches 0 if items entity @s weapon.mainhand zb:heart_{n} store success score #ate zb.t run clear @s zb:heart_{n} 1" for n in foes.BOSSES]
                                + ["execute if score #ate zb.t matches 1 as @e[tag=zb.this,limit=1] at @s run function zb:heart/grow"])
    f["heart/grow"] = f"""
scoreboard players add @s zb.pts 3
function zb:pet/obey
function zb:pet/heal
function zb:pet/name
particle minecraft:totem_of_undying ~ ~.9 ~ .6 .6 .6 .3 60
playsound minecraft:block.beacon.power_select neutral @a[distance=..24] ~ ~ ~ 1 1.4
execute on owner run tellraw @s {t("say.heart", NAME, color='"gold"')}
"""
    f["map/use"] = f"""
advancement revoke @s only zb:map
execute if score @s zb.cd > #now zb.t run return 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 40
execute unless items entity @s weapon.mainhand zb:hall_map unless items entity @s weapon.offhand zb:hall_map run return 0
execute at @s store result score #ok zb.t run loot give @s loot zb:maps/hall
execute if score #ok zb.t matches 0 run return run title @s actionbar {t("say.nomap", color='"gray"')}
clear @s zb:hall_map 1
playsound minecraft:ui.cartography_table.take_result player @s ~ ~ ~ 1 1
title @s actionbar {t("say.map", color='"gold"')}
"""
    # ---- the window: called as the player, the pet is tagged zb.this
    f["window/open"] = """
scoreboard players operation @s zb.sel = @e[tag=zb.this,limit=1] zb.id
execute as @e[tag=zb.this,limit=1] run function zb:window/read
scoreboard players enable @s zb.order
function zb:quiet/on
function zb:window/main with storage zb:w
"""
    f["window/grow"] = """
execute as @e[tag=zb.this,limit=1] run function zb:window/read
scoreboard players enable @s zb.order
function zb:quiet/on
function zb:window/grow_m with storage zb:w
"""
    f["window/read"] = "\n".join([
        "function zb:pet/name"] + [f"execute store result storage zb:w {k} int 1 run scoreboard players get @s zb.{k}" for k in ("lvl", "xp", "need", "pts", "str", "vit", "dig")] + [
        "execute store result score #h zb.t run data get entity @s Health 1", "execute store result score #m zb.t run attribute @s minecraft:max_health get 1", "execute store result storage zb:w hp int 1 run scoreboard players get #h zb.t", "execute store result storage zb:w max int 1 run scoreboard players get #m zb.t",
        "execute store result score #d zb.t run attribute @s minecraft:attack_damage get 100", "scoreboard players add #d zb.t 5", "scoreboard players operation #d zb.t /= #10 zb.t", "scoreboard players operation #e zb.t = #d zb.t", "scoreboard players operation #e zb.t %= #10 zb.t", "scoreboard players operation #d zb.t /= #10 zb.t", "execute store result storage zb:w dmg int 1 run scoreboard players get #d zb.t", "execute store result storage zb:w dmg1 int 1 run scoreboard players get #e zb.t", "execute if score @s zb.stage matches 0 run data modify storage zb:w arm set value 0", "execute if score @s zb.stage matches 1 run data modify storage zb:w arm set value 20", "execute if score @s zb.stage matches 2 run data modify storage zb:w arm set value 40", "execute if score @s zb.kind matches 6.. run data modify storage zb:w arm set value 0",
        "scoreboard players operation #h zb.t *= #20 zb.t", "scoreboard players operation #h zb.t /= #m zb.t", "execute if score #h zb.t matches 21.. run scoreboard players set #h zb.t 20", "execute store result storage zb:t h int 1 run scoreboard players get #h zb.t",
        "scoreboard players operation #x zb.t = @s zb.xp", "scoreboard players operation #x zb.t *= #20 zb.t", "scoreboard players operation #x zb.t /= @s zb.need", "execute if score #x zb.t matches 21.. run scoreboard players set #x zb.t 20", "execute store result storage zb:t x int 1 run scoreboard players get #x zb.t",
        "scoreboard players operation #g zb.t = @s zb.kind", "scoreboard players operation #g zb.t *= #3 zb.t", "scoreboard players operation #g zb.t += @s zb.stage", "execute if score @s zb.kind matches 6.. run scoreboard players operation #g zb.t -= @s zb.stage", "execute store result storage zb:t g int 1 run scoreboard players get #g zb.t",
        "execute store result storage zb:t k int 1 run scoreboard players get @s zb.kind", "function zb:window/read_m with storage zb:t"]
        + [f"execute if score @s zb.reach matches {n} run data modify storage zb:w see set value {r}" for r, n in zip(RADII, count)]
        + [f'data modify storage zb:w p{i} set value "{ui.picture(ui._plates[n], ui.PLATE[0])}"' for i, n in ((1, "follow"), (2, "defend"), (3, "mine"), (4, "wait"), (6, "any"), (7, "grow"))]
        + [f'execute if score @s zb.mode matches {m} run data modify storage zb:w p{i} set value "{ui.picture(ui._plates[n], ui.PLATE[0])}"' for m, i, n in ((0, 1, "follow_on"), (2, 2, "defend_on"), (3, 3, "mine_on"), (1, 4, "wait_on"))]
        + [f'data modify storage zb:w l2 set value "defend.tip"', f'execute if score @s zb.kind matches 7.. run data modify storage zb:w p2 set value "{ui.picture(ui._plates["off"], ui.PLATE[0])}"', 'execute if score @s zb.kind matches 7.. run data modify storage zb:w l2 set value "defend.no"',
           'data modify storage zb:w l6 set value "any"', 'execute if score @s zb.rare matches 1 run data modify storage zb:w l6 set value "rare"', f'execute if score @s zb.rare matches 1 run data modify storage zb:w p6 set value "{ui.picture(ui._plates["rare"], ui.PLATE[0])}"',
           f'execute if score @s zb.pts matches 1.. run data modify storage zb:w p7 set value "{ui.picture(ui._plates["grow_on"], ui.PLATE[0])}"'])
    f["window/read_m"] = "\n".join(f"$data modify storage zb:w {a} set from storage zb:k {b}[$({c})]" for a, b, c in (("hpbar", "hp", "h"), ("xpbar", "xp", "x"), ("face", "face", "g"), ("color", "color", "k"), ("gift", "gift", "k")))
    art = lambda text, **more: "{" + ",".join([f'text:"{text}"', f'font:"{F}"', "shadow_color:0"] + [f"{k}:{v}" for k, v in more.items()]) + "}"
    line, side = '{text:"\\n"}', '{text:"' + ui.gap(76) + f'",font:"{F}"' + "}"
    plain = lambda text, color="white": f'{{text:"{text}",color:"{color}"}}'
    panel, rim = ui.card()
    sign = lambda n: art(ui._signs[n])

    def body(last):
        return ('{type:"minecraft:plain_message",width:304,contents:[' + ",".join([
            '{text:""}', art(panel), art(rim, color='"$(color)"'), art(ui.gap(-141) + "$(face)" + ui.gap(68)), line,
            side, "$(name)", plain("  "), t("lvl", '"$(lvl)"', color='"#ffd75e"'), line,
            art(ui.gap(76) + "$(hpbar)"), line, side, sign("heart"), plain(" $(hp) / $(max)"), line,
            art(ui.gap(76) + "$(xpbar)"), line, side, sign("star"), plain(" $(xp) / $(need)"), line, line] + last) + "]}")

    def button(plate, key, order, tip=None, args=(), tip_args=(), color="white"):
        """A label is as wide as its text to both sides of the plate: an unseen copy, the plate, the text from the plate's sign on."""
        tip = tip or key + ".tip"
        look = plate if plate.startswith("$(") else ui.picture(ui._plates[plate], ui.PLATE[0])
        return ("{label:[" + ",".join(['{text:""}', t(key, *args, font=f'"{ui.BLANK}"', shadow_color=0), art(ui.gap(-20) + look + ui.gap(-27)), t(key, *args, color=f'"{color}"'), art(ui.gap(7))]) + f"],width:{ui.PLATE[0] + 2},tooltip:" + t(tip, *tip_args)
                + f',action:{{type:"run_command",command:"trigger zb.order set {order}"}}}}')

    stats = [side, sign("sword"), plain(" $(dmg).$(dmg1)   "), sign("shield"), plain(" $(arm)%   "), sign("eye"), plain(" $(see)")]
    done = lambda plate, key, order: button(plate, key, order, tip=key)
    f["window/main"] = ('$dialog show @s {type:"minecraft:multi_action",title:$(name),pause:0b,can_close_with_escape:1b,after_action:"close",columns:3,body:[' + body(stats) + "],actions:[" + ",".join([
        button("$(p1)", "follow", 1), button("$(p2)", "defend", 2, tip="$(l2)"), button("$(p3)", "mine", 3), button("$(p4)", "wait", 4), button("call", "call", 5), button("$(p6)", "$(l6)", 6),
        button("$(p7)", "grow", 7, tip_args=('"$(pts)"',)), button("next", "next", 8), done("close", "close", 10)]) + "]}")
    f["window/grow_m"] = ('$dialog show @s {type:"minecraft:multi_action",title:$(name),pause:0b,can_close_with_escape:1b,after_action:"close",columns:3,body:[' + body([side, sign("point"), plain(" "), t("points", '"$(pts)"', color='"#7dffb0"')])
                          + ',{type:"minecraft:plain_message",width:304,contents:$(gift)}],actions:[' + ",".join([button("str", "str", 11, args=('"$(str)"',)), button("vit", "vit", 12, args=('"$(vit)"',)), button("dig", "dig", 13, args=('"$(dig)"',)), done("back", "back", 9)]) + "]}")
    # ---- orders from the window
    f["order/run"] = f"""
function zb:quiet/off
scoreboard players operation #o zb.t = @s zb.order
scoreboard players set @s zb.order 0
execute if score #o zb.t matches 10 run return 0
scoreboard players operation #sel zb.t = @s zb.sel
tag @s add zb.me
tag @e[tag=zb.this] remove zb.this
execute as @e[tag=zb.pet] if score @s zb.id = #sel zb.t if function zb:pet/is_mine run tag @s add zb.this
execute unless entity @e[tag=zb.this,limit=1] run title @s actionbar {t("say.far", color='"red"')}
execute as @e[tag=zb.this,limit=1] at @s run function zb:order/pet
execute if entity @e[tag=zb.this,limit=1] run function zb:order/player
tag @e[tag=zb.this] remove zb.this
tag @s remove zb.me
"""
    say = lambda key: f"execute on owner run title @s actionbar {t('say.' + key, NAME, color=chr(34) + 'white' + chr(34))}"
    f["order/pet"] = "\n".join(["function zb:pet/name"] + [f"execute if score #o zb.t matches {o} run function zb:order/{n}" for o, n in ((1, "follow"), (3, "mine"), (4, "wait"), (5, "call"), (6, "ore"), (11, "str"), (12, "vit"), (13, "dig"))]
                                + ["execute if score #o zb.t matches 2 if score @s zb.kind matches ..6 run function zb:order/defend"])
    nod = "particle minecraft:happy_villager ~ ~1 ~ .4 .3 .4 0 6"
    for n, mode, key in (("follow", 0, "follow"), ("wait", 1, "wait"), ("defend", 2, "defend"), ("mine", 3, "mine")):
        f[f"order/{n}"] = f"scoreboard players set @s zb.mode {mode}\n" + ("scoreboard players set @s zb.quiet 0\nscoreboard players set @s zb.wait 0\nscoreboard players set @s zb.si 0\n" if n == "mine" else "") + f"function zb:pet/obey\n{nod}\n{say(key)}"
    f["order/call"] = "execute if score @s zb.mode matches 1 run scoreboard players set @s zb.mode 0\nfunction zb:pet/come\nfunction zb:pet/obey\n" + say("come")
    f["order/ore"] = f"""
scoreboard players add @s zb.rare 1
execute if score @s zb.rare matches 2.. run scoreboard players set @s zb.rare 0
scoreboard players set @s zb.si 0
execute if score @s zb.rare matches 0 {say("any")[8:]}
execute if score @s zb.rare matches 1 {say("rare")[8:]}
"""
    for n in ("str", "vit", "dig"):
        f[f"order/{n}"] = f"""
execute unless score @s zb.pts matches 1.. run return 0
execute if score @s zb.{n} matches 10.. run return 0
scoreboard players remove @s zb.pts 1
scoreboard players add @s zb.{n} 1
function zb:pet/apply
{"function zb:pet/heal" if n == "vit" else ""}
particle minecraft:enchant ~ ~1.4 ~ .4 .4 .4 .5 30
playsound minecraft:block.enchantment_table.use neutral @a[distance=..16] ~ ~ ~ .8 1.4
"""
    f["order/player"] = """
execute if score #o zb.t matches 1..4 at @s run playsound minecraft:block.note_block.bell player @s ~ ~ ~ .5 1.6
execute if score #o zb.t matches 6 run function zb:window/open
execute if score #o zb.t matches 7 run function zb:window/grow
execute if score #o zb.t matches 8 run function zb:order/next
execute if score #o zb.t matches 9 run function zb:window/open
execute if score #o zb.t matches 11..13 run function zb:window/grow
"""
    f["order/next"] = f"""
scoreboard players set #best zb.t 2147483647
scoreboard players set #first zb.t 2147483647
execute as @e[tag=zb.pet] if function zb:pet/is_mine run function zb:order/next_one
execute if score #best zb.t matches 2147483647 run scoreboard players operation #best zb.t = #first zb.t
execute if score #best zb.t = #sel zb.t run return run title @s actionbar {t("say.alone", color='"gray"')}
tag @e[tag=zb.this] remove zb.this
execute as @e[tag=zb.pet] if score @s zb.id = #best zb.t run tag @s add zb.this
function zb:window/open
"""
    f["order/next_one"] = """
scoreboard players operation #first zb.t < @s zb.id
execute if score @s zb.id > #sel zb.t run scoreboard players operation #best zb.t < @s zb.id
"""
    # ---- what a full suit gives
    from ores import SUITS
    slots = (("head", "helmet"), ("chest", "chestplate"), ("legs", "leggings"), ("feet", "boots"))
    f["suit"] = "\n".join("execute " + " ".join(f"if items entity @s armor.{s} zb:{n}_{a}" for s, a in slots) + f" run function zb:suit/{n}" for n in SUITS)
    for n, (_, _, effects) in SUITS.items():
        f[f"suit/{n}"] = "\n".join(f"effect give @s minecraft:{e} {15 if e == 'night_vision' else 5} {a} true" for e, a in effects)
    return {k: v.strip("\n").replace("zb:", ID + ":") + "\n" for k, v in f.items()}


def advancements():
    """Unseen ones: their rewards are functions that run as the player."""
    holds = lambda trigger, items: {"trigger": f"minecraft:{trigger}", "conditions": {"item": {"items": items}}}
    whistle = lambda trigger: holds(trigger, f"{ID}:whistle")
    return {name: {"criteria": {"now": criterion}, "rewards": {"function": f"{ID}:{function}"}} for name, criterion, function in (
        ("whistle_pet", whistle("player_interacted_with_entity"), "whistle/pet"), ("whistle_air", whistle("using_item"), "whistle/air"), ("senses", {"trigger": "minecraft:tick"}, "senses"),
        ("heart", holds("player_interacted_with_entity", [f"{ID}:heart_{n}" for n in foes.BOSSES]), "heart/give"), ("map", holds("using_item", f"{ID}:hall_map"), "map/use"))}


# ------------------------------------------------------------------ pictures of the items
def whistle():
    """A carved bone whistle on a cord, with a feather and a bead of crystal."""
    c = Canvas(32)
    X, Y = c.x + .5, c.y + .5
    bone, dark, feather, gem = ramp("4a3a2e 8a7660 c2b091 e8dcbc fffbe8"), ramp("1b100a 3b2415 6b4426 9b6a3c"), ramp("0f4a52 14848a 2ec4bd 8af0dc e6fffa"), ramp("6b3206 c26a0c ffa726 ffd473 fff5d0")
    c.paint((np.abs(np.hypot((X - 20) / 1.05, Y - 9) - 7.4) < .9) & ((X > 19) | (Y < 9)), .55 + .2 * (X + Y < 27), dark)
    c.paint(poly(X, Y, [(3, 17), (17, 9), (20.4, 14.4), (6.4, 22.6)]), .74 - .5 * np.clip(((X - 3) * .5 + (Y - 17)) / 9 + .1, 0, 1), bone)
    c.paint(np.hypot(X - 20, Y - 15.6) < 6, .72 - .42 * np.clip(((X - 20) + (Y - 15.6)) / 9 + .4, 0, 1), bone)
    c.paint(np.hypot(X - 20.4, Y - 16) < 2.7, .06, dark, outline=False); c.paint(poly(X, Y, [(11, 11.4), (13.4, 10), (14.6, 12.4), (12.2, 13.6)]), .06, dark, outline=False)
    for k in range(3):
        c.paint(np.abs((X - 6 - k * 1.7) * .87 - (Y - 19.6 + k * .95) * -.5 * 0 - 0) + np.abs(Y - 18.6 + k * .95) < 1.1, .2, dark, outline=False)
    c.paint(np.hypot(X - 25.6, Y - 22) < 2, .75 - .3 * (X + Y > 48), gem)
    c.paint((np.abs(X - 26.4 - (Y - 27) * .12) < 2.3 * np.sin(np.clip((Y - 23) / 8.4, 0, 1) * np.pi) ** .6) & (Y > 23), .62 - .3 * (X > 26.4) + .1 * (np.floor(Y) % 2), feather)
    return c.outline().image()


def hall_map():
    """An old map with a way to a crowned skull."""
    c = Canvas(32)
    X, Y = c.x + .5, c.y + .5
    paper, ink, red, gold = ramp("5a3d1c 94703c c9a766 e6cd92 f8e8bd"), ramp("2a1608 4a2c12 6b4426 8a5f38"), ramp("5c0f12 9c1c1c d8382c ff7a5a"), ramp("7a5200 c98f0c ffcf2a fff0a0")
    edge = 1.1 * np.sin(Y * 1.1) + .6 * np.sin(Y * 2.7)
    c.paint((X > 4.4 + edge) & (X < 27.6 + .8 * np.sin(Y * 1.4 + 2)) & (Y > 4) & (Y < 28), .74 - .22 * np.clip((X + Y - 20) / 30, 0, 1) - .16 * (np.abs(X - 12) < .6) - .12 * (np.abs(X - 20) < .6) + .08 * (np.sin(X * 1.9) * np.sin(Y * 1.6) > .55), paper)
    for y0 in (3.6, 28.4):
        c.paint((np.abs(Y - y0) < 2.1) & (np.abs(X - 16) < 13), .85 - .4 * np.abs(Y - y0 + .6) / 2.1, paper); c.paint((np.abs(Y - y0) < 1) & (np.abs(np.abs(X - 16) - 13) < .9), .2, ink, outline=False)
    for k, (x, y) in enumerate(((8, 24), (10.4, 22.6), (12.4, 20.6), (12.8, 18), (14.4, 16.2))):  # the way
        c.paint(np.hypot(X - x, Y - y) < 1, .3, ink, outline=False)
    c.paint((np.hypot(X - 19.6, Y - 13.4) < 4.2) | (np.abs(X - 19.6) < 2.4) & (np.abs(Y - 17.6) < 1.5), .96, paper, outline=False); c.paint(((np.hypot(X - 17.9, Y - 13.6) < 1.3) | (np.hypot(X - 21.3, Y - 13.6) < 1.3) | (np.abs(X - 19.6) < .6) & (np.abs(Y - 16) < .8) | (np.abs(np.abs(X - 19.6) - 1.2) < .5) & (np.abs(Y - 18.2) < .9)), .05, ink, outline=False)
    c.paint(poly(X, Y, [(15.6, 9.8), (15, 5.8), (17.6, 7.8), (19.6, 5), (21.6, 7.8), (24.2, 5.8), (23.6, 9.8)]), .75, gold, outline=False)
    c.paint(((np.abs((X - 23) - (Y - 23)) < 1) | (np.abs((X - 23) + (Y - 23)) < 1)) & (np.hypot(X - 23, Y - 23) < 3.4), .6, red, outline=False)
    return c.outline().image()


def egg(name):
    """An egg that shows whose it is."""
    c = Canvas(32)
    X, Y = c.x + .5, c.y + .5
    look = {"stonemaw": ("1c1e22 3a3f47 565d67 767e89 9aa2ac", "0a4f58 12939a 2bd9cf 7dfbe6 e6fffa"), "firemane": ("140b0c 241314 3a1d1b 552a22 7a3d2a", "8a1206 d63a0c ff7a18 ffb52e ffe573"), "frostfang": ("6d86a3 a9c3dc cfe0ef e8f2fa ffffff", "1d5fa8 3a9be0 7fd4ff c8f1ff ffffff"),
            "woodward": ("22140a 3a2412 57381d 78512c 9c7143", "16330f 27591b 3f8429 63ad3a 93d655"), "stormwing": ("0c1430 16245a 21398c 3157c4 4f82ec", "a86a00 ffc21a ffe04a fff4a0 ffffff")}[name]
    shell, mark = ramp(look[0]), ramp(look[1])
    half = np.where(Y < 19, 10.4 * np.sqrt(np.clip(1 - ((19 - Y) / 16.4) ** 2, 0, 1)), 10.4 * np.sqrt(np.clip(1 - ((Y - 19) / 10.4) ** 2, 0, 1)))
    m = np.abs(X - 16) < half
    c.paint(m, .85 - .62 * np.clip((X - 8 + Y - 6) / 30, 0, 1) + .06 * (np.sin(X * 1.7) * np.sin(Y * 1.3) > .4), shell)
    on = lambda mask, tone: c.paint(mask & m & (np.abs(X - 16) < half - 1), tone, mark, outline=False)
    if name == "stonemaw":
        for x, y, h in ((11, 25, 9), (16, 27, 14), (21, 25, 8), (24, 22, 5), (8, 21, 5)):
            on(poly(X, Y, [(x - 2, y), (x - 1.6, y - h * .7), (x, y - h), (x + 1.6, y - h * .7), (x + 2, y)]), .75 - .35 * (X > x) + .1 * (Y < y - h * .7))
    elif name == "firemane":
        on(Y > 24 - 9 * np.abs(np.sin(X * .52)) * (.6 + .4 * np.sin(X * .3)), np.clip((Y - 13) / 16, .1, .95))
    elif name == "frostfang":
        for a in (0, np.pi / 3, 2 * np.pi / 3):
            u, v = (X - 16) * np.cos(a) + (Y - 17) * np.sin(a), -(X - 16) * np.sin(a) + (Y - 17) * np.cos(a)
            on((np.abs(v) < 1) & (np.abs(u) < 8), .5); on((np.abs(np.abs(v) - (np.abs(u) - 4)) < .8) & (np.abs(u) > 4) & (np.abs(u) < 7), .35)
    elif name == "woodward":
        on(np.hypot((X - 16) + (Y - 17) * .5, (Y - 17) * .55) < 5.2 * np.cos(np.clip((Y - 17) / 10, -1, 1) * np.pi / 2), .6 + .2 * (X < 16)); on(np.abs((X - 16) + (Y - 17) * .5) < .7, .15)
        on(np.hypot(X - 10, Y - 24) < 2.4, .8); on(np.hypot(X - 22, Y - 12) < 2, .8)
    else:
        on(poly(X, Y, [(18.6, 6), (10.4, 18), (15, 18), (12, 27), (22, 14.6), (17, 14.6), (21, 6)]), .55 + .35 * (X + Y < 33))
    c.paint(np.hypot((X - 11.6) / 1.4, (Y - 10.4) / 2.6) < 1, .97, shell, outline=False)
    return c.outline().image()


# ------------------------------------------------------------------ files
def build(w, text, png, lang, own_ores):
    ru, en = lang["ru_ru"], lang["en_us"]
    for key, (r, e) in TEXT.items():
        ru[f"{ID}.{key}"], en[f"{ID}.{key}"] = r, e
    for key in ("follow", "defend", "mine", "wait", "call", "next", "any", "rare", "grow", "str", "vit", "dig", "back", "close"):
        for text_ in TEXT[key]:
            assert 20 <= ui.width(text_.replace("%s", "10")) <= 66, text_
    for n, k in KIND.items():
        ru[f"{ID}.gift.{n}"], en[f"{ID}.gift.{n}"] = k["gift"]
    for path, body in functions().items():
        text(f"data/{ID}/function/{path}.mcfunction", body)
    w("data/minecraft/tags/function/load.json", {"values": [f"{ID}:load"]})
    w("data/minecraft/tags/function/tick.json", {"values": [f"{ID}:tick"]})
    # tags
    maybe = lambda ids: [{"id": f"minecraft:{i}", "required": False} for i in ids]
    from ores import ORES, ore_blocks
    # Commands of Horizon do not know a mod's own block tags, so our ores join the game's own tag of ores.
    w("data/minecraft/tags/block/ores.json", {"values": [f"{ID}:{b}" for n in ORES for b in ore_blocks(n)] + maybe(["ancient_debris"])})
    w("data/minecraft/tags/block/wolves_spawnable_on.json", {"values": maybe(GROUND)})
    # the whistle
    png("item/whistle", whistle())
    w(f"data/{ID}/horizon/item/whistle.json", {"template": "minecraft:stick", "max_stack_size": 1, "rarity": "uncommon", "components": {
        "minecraft:consumable": {"consume_seconds": 10000, "animation": "toot_horn", "has_consume_particles": False, "sound": "minecraft:intentionally_empty"},
        "minecraft:lore": [{"translate": f"{ID}.whistle.1", "color": "gray", "italic": False}, {"translate": f"{ID}.whistle.2", "color": "gray", "italic": False}]}})
    from ores import flat
    flat(w, "whistle")
    w(f"data/{ID}/recipe/whistle.json", {"type": "minecraft:crafting_shapeless", "category": "equipment", "ingredients": ["minecraft:bone", "minecraft:string", "minecraft:feather"], "result": {"id": f"{ID}:whistle"}})
    ru[f"item.{ID}.whistle"], en[f"item.{ID}.whistle"] = "Свисток укротителя", "Tamer's Whistle"
    ru[f"{ID}.whistle.1"], en[f"{ID}.whistle.1"] = "Нажмите на питомца: окно приказов", "Use on a pet: the window of orders"
    ru[f"{ID}.whistle.2"], en[f"{ID}.whistle.2"] = "В воздух: окно ближайшего питомца", "Use in the air: the nearest pet's window"
    # the map
    png("item/hall_map", hall_map()); flat(w, "hall_map")
    w(f"data/{ID}/horizon/item/hall_map.json", {"template": "minecraft:stick", "max_stack_size": 16, "rarity": "uncommon", "components": {
        "minecraft:consumable": {"consume_seconds": 10000, "animation": "none", "has_consume_particles": False, "sound": "minecraft:intentionally_empty"},
        "minecraft:lore": [{"translate": f"{ID}.hall_map.1", "color": "gray", "italic": False}]}})
    w(f"data/{ID}/recipe/hall_map.json", {"type": "minecraft:crafting_shapeless", "category": "equipment", "ingredients": ["minecraft:paper", "minecraft:compass", f"{ID}:amber"], "result": {"id": f"{ID}:hall_map"}})
    w(f"data/{ID}/tags/worldgen/structure/on_hall_maps.json", {"values": [f"{ID}:{n}" for n in halls.HALLS]})
    w(f"data/{ID}/loot_table/maps/hall.json", {"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": "minecraft:buried_treasure_map", "modifier": [
        {"type": "minecraft:exploration_map", "destination": f"#{ID}:on_hall_maps", "decoration": "minecraft:red_x", "zoom": 2, "search_radius": 60, "skip_existing_chunks": False}, {"type": "minecraft:filtered", "item_filter": {"predicates": {"minecraft:map_id": {}}}, "on_fail": {"type": "minecraft:discard"}}, {"type": "minecraft:set_name", "name": {"translate": f"{ID}.map.name", "color": "gold", "italic": False}, "target": "item_name"}]}]}]})
    ru[f"item.{ID}.hall_map"], en[f"item.{ID}.hall_map"] = "Карта логова", "Map of a Hall"
    ru[f"{ID}.hall_map.1"], en[f"{ID}.hall_map.1"] = "Нажмите: отметит ближайшее логово босса", "Use it to mark the nearest hall of a boss"
    for name, value in advancements().items():
        w(f"data/{ID}/advancement/{name}.json", value)
    # the beasts
    tab, built = [f"{ID}:whistle", f"{ID}:hall_map"], {}
    for n in OWN:
        k = KIND[n]
        frames, worn = built[n] = bodies.build(n)
        ru[f"entity.{ID}.{n}"], en[f"entity.{ID}.{n}"] = k["ru"], k["en"]
        w(f"data/{ID}/horizon/entity_type/{n}.json", {"template": "minecraft:wolf", "attributes": {"minecraft:max_health": float(k["hp"]), "minecraft:attack_damage": k["dmg"] / 10, "minecraft:movement_speed": k["speed"] / 1000}, "sounds": k["sounds"], "shadow_radius": 0.0})
        w(f"data/{ID}/loot_table/entities/{n}.json", {"type": "minecraft:entity", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": i, "modifier": [{"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]}]} for i, lo, hi in k["drops"]], "random_sequence": f"{ID}:entities/{n}"})
        w(f"data/{ID}/tags/worldgen/biome/home_{n}.json", {"values": k["home"]})
        w(f"data/{ID}/neoforge/biome_modifier/home_{n}.json", {"type": "neoforge:add_spawns", "biomes": f"#{ID}:home_{n}", "spawners": [{"type": f"{ID}:{n}", "weight": k["weight"], "minCount": 1, "maxCount": 2}]})
        it = f"{n}_spawn_egg"
        png(f"item/{it}", egg(n)); flat(w, it)
        w(f"data/{ID}/horizon/item/{it}.json", {"template": "minecraft:wolf_spawn_egg", "components": {"minecraft:entity_data": {"id": f"{ID}:{n}"}}})
        ru[f"item.{ID}.{it}"], en[f"item.{ID}.{it}"] = f"Яйцо призыва: {k['ru']}", f"{k['en']} Spawn Egg"
        tab.append(f"{ID}:{it}")
        # its pictures: one model for every pose, and the armour it grows over them
        png(f"item/beast/{n}", frames[0].image); png(f"item/beast/{n}_armour", worn[1, 0].image)
        tints = [{"type": "minecraft:custom_model_data", "index": 0, "default": 16777215}]
        ref = lambda path: {"type": "minecraft:model", "model": f"{ID}:item/beast/{path}", "tints": tints}
        for i, m in enumerate(frames):
            w(f"assets/{ID}/models/item/beast/{n}_{i}.json", m.json(f"{ID}:item/beast/{n}", tint=True))
        for (stage, sit), m in worn.items():
            w(f"assets/{ID}/models/item/beast/{n}_armour_{stage}{'_sit' if sit else ''}.json", m.json(f"{ID}:item/beast/{n}_armour", tint=True))
        pick = lambda index, entries, fallback: {"type": "minecraft:range_dispatch", "property": "minecraft:custom_model_data", "index": index, "entries": [{"threshold": a, "model": b} for a, b in entries], "fallback": fallback}
        armour = lambda s: pick(0, [(9, ref(f"{n}_armour_{s}_sit")), (10, ref(f"{n}_armour_{s}"))], ref(f"{n}_armour_{s}"))
        w(f"assets/{ID}/items/beast/{n}.json", {"model": {"type": "minecraft:composite", "models": [pick(0, [(i, ref(f"{n}_{i}")) for i in range(len(frames))], ref(f"{n}_0")), pick(1, [(1, armour(1)), (2, armour(2))], {"type": "minecraft:empty"})]}})
    tab += foes.files(w, png, lang)
    ui.build(w, png, built)
    png("icon", ui.icon(built), "")
    return tab


if __name__ == "__main__":
    from PIL import Image
    import sys
    sheet = Image.new("RGBA", (6 * 200, 200), (96, 100, 106, 255))
    for i, im in enumerate([whistle()] + [egg(n) for n in OWN]):
        sheet.alpha_composite(im.resize((192, 192), Image.NEAREST), (i * 200 + 4, 4))
    sheet.save(sys.argv[1])
