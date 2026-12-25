data modify entity @s NoAI set value 1b
execute facing entity @p[distance=..48,gamemode=!creative,gamemode=!spectator] feet run tp @s ~ ~ ~ ~ 0
scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
playsound minecraft:entity.evoker.prepare_attack hostile @a[distance=..40] ~ ~ ~ 1.4 1.5
particle minecraft:snowflake ^ ^3 ^1.4 .4 .4 .4 .02 30
