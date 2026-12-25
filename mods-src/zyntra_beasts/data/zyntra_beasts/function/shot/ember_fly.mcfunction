tp @s ^ ^-0.0 ^0.75
particle minecraft:flame ~ ~ ~ .06 .06 .06 .01 2
execute at @s positioned ~ ~-.9 ~ if entity @a[distance=..1.25,gamemode=!creative,gamemode=!spectator,limit=1] run return run execute at @s run function zyntra_beasts:shot/ember_hit
execute at @s positioned ~ ~-.6 ~ if entity @e[tag=zb.pet,distance=..1.25,limit=1] run return run execute at @s run function zyntra_beasts:shot/ember_hit
execute at @s unless block ~ ~ ~ #minecraft:replaceable run function zyntra_beasts:shot/ember_hit
