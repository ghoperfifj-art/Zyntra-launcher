tp @s ^ ^-0.0 ^0.7
particle minecraft:electric_spark ~ ~ ~ .2 .2 .2 .05 3
execute at @s positioned ~ ~-.9 ~ if entity @a[distance=..1.35,gamemode=!creative,gamemode=!spectator,limit=1] run return run execute at @s run function zyntra_beasts:shot/spark_hit
execute at @s positioned ~ ~-.6 ~ if entity @e[tag=zb.pet,distance=..1.35,limit=1] run return run execute at @s run function zyntra_beasts:shot/spark_hit
execute at @s unless block ~ ~ ~ #minecraft:replaceable run function zyntra_beasts:shot/spark_hit
