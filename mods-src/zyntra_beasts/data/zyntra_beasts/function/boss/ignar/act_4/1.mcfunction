data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 640
playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..40] ~ ~ ~ 1.6 0.8
particle minecraft:flame ~ ~2 ~ 1.4 1.6 1.4 .06 60
