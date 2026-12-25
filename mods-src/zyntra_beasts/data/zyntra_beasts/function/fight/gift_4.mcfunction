effect give @s minecraft:regeneration 5 1 true
execute on owner if entity @s[distance=..14] run effect give @s minecraft:regeneration 5 1
execute on owner if entity @s[distance=..14] at @s run particle minecraft:happy_villager ~ ~1 ~ .4 .6 .4 0 12
execute on target run effect give @s minecraft:poison 4 0
playsound minecraft:block.azalea_leaves.place neutral @a[distance=..16] ~ ~ ~ 1.2 .8
