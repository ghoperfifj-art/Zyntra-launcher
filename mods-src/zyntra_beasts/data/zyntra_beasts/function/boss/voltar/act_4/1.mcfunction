scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 640
playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..40] ~ ~ ~ 1.6 1.5
particle minecraft:electric_spark ~ ~2 ~ 2.4 1.2 2.4 .5 60
