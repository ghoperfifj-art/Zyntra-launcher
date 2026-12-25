data modify entity @s NoAI set value 1b
execute facing entity @p[distance=..48,gamemode=!creative,gamemode=!spectator] feet run tp @s ~ ~ ~ ~ 0
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:entity.ravager.attack hostile @a[distance=..40] ~ ~ ~ 1.8 0.6
particle minecraft:flame ^ ^.2 ^1 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^2 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^3 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^4 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^5 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^6 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^7 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^8 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^9 .1 .1 .1 .01 4
particle minecraft:flame ^ ^.2 ^10 .1 .1 .1 .01 4
