# it drinks from the ground; a blow breaks it off
execute store result score #h zb.t run data get entity @s HurtTime
execute if score #h zb.t matches 1.. run return run function zyntra_beasts:boss/over
execute store result score #h zb.t run data get entity @s Health
scoreboard players add #h zb.t 5
execute store result entity @s Health float 1 run scoreboard players get #h zb.t
particle minecraft:happy_villager ~ ~2.4 ~ 1.6 1.8 1.6 0 30
playsound minecraft:block.beacon.ambient hostile @a[distance=..40] ~ ~ ~ 1.6 1.6
