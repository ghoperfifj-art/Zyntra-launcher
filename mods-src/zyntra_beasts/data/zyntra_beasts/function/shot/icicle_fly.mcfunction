tp @s ^ ^-0.0 ^0.85
particle minecraft:snowflake ~ ~ ~ .04 .04 .04 .01 2
execute at @s positioned ~ ~-.9 ~ if entity @a[distance=..1.25,gamemode=!creative,gamemode=!spectator,limit=1] run return run execute at @s run function zyntra_beasts:shot/icicle_hit
execute at @s positioned ~ ~-.6 ~ if entity @e[tag=zb.pet,distance=..1.25,limit=1] run return run execute at @s run function zyntra_beasts:shot/icicle_hit
execute at @s unless block ~ ~ ~ #minecraft:replaceable run function zyntra_beasts:shot/icicle_hit
