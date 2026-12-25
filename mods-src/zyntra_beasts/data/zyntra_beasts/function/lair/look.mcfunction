execute store result score #d zb.t run difficulty
execute if score #d zb.t matches 0 run return 0
execute if score @s zb.wait > #now zb.t run return 0
execute unless score @s zb.den matches 1.. run function zyntra_beasts:lair/number
scoreboard players operation #den zb.t = @s zb.den
scoreboard players set #alive zb.t 0
execute as @e[tag=zb.boss] if score @s zb.den = #den zb.t run scoreboard players set #alive zb.t 1
# one that is falling just now still has its body here
execute as @e[type=minecraft:item_display,tag=zb.bb] if score @s zb.den = #den zb.t run scoreboard players set #alive zb.t 1
execute if score #alive zb.t matches 1 run return 0
execute unless entity @a[distance=..42,limit=1] run return 0
execute if entity @s[tag=zb.l_gromm] run return run function zyntra_beasts:lair/gromm
execute if entity @s[tag=zb.l_ignar] run return run function zyntra_beasts:lair/ignar
execute if entity @s[tag=zb.l_krista] run return run function zyntra_beasts:lair/krista
execute if entity @s[tag=zb.l_rotroot] run return run function zyntra_beasts:lair/rotroot
execute if entity @s[tag=zb.l_voltar] run return run function zyntra_beasts:lair/voltar
