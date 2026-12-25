tp @s ^ ^-0.0 ^0.9
particle minecraft:flame ~ ~ ~ .3 .3 .3 .03 6
execute at @s positioned ~ ~-.9 ~ if entity @a[distance=..1.6,gamemode=!creative,gamemode=!spectator,limit=1] run return run execute at @s run function zyntra_beasts:shot/meteor_hit
execute at @s positioned ~ ~-.6 ~ if entity @e[tag=zb.pet,distance=..1.6,limit=1] run return run execute at @s run function zyntra_beasts:shot/meteor_hit
execute at @s unless block ~ ~ ~ #minecraft:replaceable run function zyntra_beasts:shot/meteor_hit
