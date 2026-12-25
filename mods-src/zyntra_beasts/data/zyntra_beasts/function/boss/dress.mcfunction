tag @s add zb.boss
data modify entity @s PersistenceRequired set value 1b
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 200
execute if entity @s[type=zyntra_beasts:voltar] run data merge entity @s {NoAI:1b,NoGravity:1b}
execute if entity @s[type=zyntra_beasts:voltar] run tag @s add zb.flies
execute if entity @s[tag=!zb.sleep] run function zyntra_beasts:boss/wake
