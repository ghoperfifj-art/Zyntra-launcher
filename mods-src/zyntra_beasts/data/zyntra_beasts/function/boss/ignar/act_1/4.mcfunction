particle minecraft:flame ^-0.40 ^2.08 ^2 0.24 .3 0.24 .03 9
particle minecraft:flame ^0.00 ^2.08 ^2 0.24 .3 0.24 .03 9
particle minecraft:flame ^0.40 ^2.08 ^2 0.24 .3 0.24 .03 9
particle minecraft:flame ^-0.80 ^1.76 ^4 0.48 .3 0.48 .03 9
particle minecraft:flame ^0.00 ^1.76 ^4 0.48 .3 0.48 .03 9
particle minecraft:flame ^0.80 ^1.76 ^4 0.48 .3 0.48 .03 9
particle minecraft:flame ^-1.20 ^1.44 ^6 0.72 .3 0.72 .03 9
particle minecraft:flame ^0.00 ^1.44 ^6 0.72 .3 0.72 .03 9
particle minecraft:flame ^1.20 ^1.44 ^6 0.72 .3 0.72 .03 9
particle minecraft:flame ^-1.60 ^1.12 ^8 0.96 .3 0.96 .03 9
particle minecraft:flame ^0.00 ^1.12 ^8 0.96 .3 0.96 .03 9
particle minecraft:flame ^1.60 ^1.12 ^8 0.96 .3 0.96 .03 9
particle minecraft:flame ^-2.00 ^0.80 ^10 1.20 .3 1.20 .03 9
particle minecraft:flame ^0.00 ^0.80 ^10 1.20 .3 1.20 .03 9
particle minecraft:flame ^2.00 ^0.80 ^10 1.20 .3 1.20 .03 9
execute positioned ^ ^ ^3.4 as @a[distance=..2.6,gamemode=!creative,gamemode=!spectator] run damage @s 5 minecraft:fireball by @n[tag=zb.now]
execute positioned ^ ^ ^3.4 as @e[tag=zb.pet,distance=..2.6] run damage @s 2.5 minecraft:fireball by @n[tag=zb.now]
execute positioned ^ ^ ^7.4 as @a[distance=..3.6,gamemode=!creative,gamemode=!spectator] run damage @s 5 minecraft:fireball by @n[tag=zb.now]
execute positioned ^ ^ ^7.4 as @e[tag=zb.pet,distance=..3.6] run damage @s 2.5 minecraft:fireball by @n[tag=zb.now]
execute positioned ^ ^ ^3.4 run execute as @a[distance=..2.6,gamemode=!creative,gamemode=!spectator] at @s run function zyntra_beasts:shot/ignite
execute positioned ^ ^ ^7.4 run execute as @a[distance=..3.4,gamemode=!creative,gamemode=!spectator] at @s run function zyntra_beasts:shot/ignite
playsound minecraft:item.firecharge.use hostile @a[distance=..40] ~ ~ ~ 1.4 0.6
