data modify entity @s NoAI set value 1b
execute facing entity @p[distance=..48,gamemode=!creative,gamemode=!spectator] feet run tp @s ~ ~ ~ ~ 0
scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
playsound minecraft:entity.blaze.burn hostile @a[distance=..40] ~ ~ ~ 1.6 0.6
particle minecraft:flame ^ ^2.6 ^2 .3 .3 .3 .02 20
