schedule function zyntra_beasts:every/40 40t replace
execute as @a run function zyntra_beasts:suit
# out of a fight its wounds close by themselves
execute as @e[tag=zb.pet,tag=!zb.hunting,tag=!zb.fainted] run effect give @s minecraft:regeneration 3 1 true
# a zombie that stays under water would turn into a drowned one, and nobody would see it
execute as @e[tag=zb.fiend] at @s if block ~ ~1 ~ minecraft:water run data modify entity @s InWaterTime set value 0
execute as @e[tag=zb.pet] unless score @s zb.ver = #ver zb.t at @s run function zyntra_beasts:pet/renumber
