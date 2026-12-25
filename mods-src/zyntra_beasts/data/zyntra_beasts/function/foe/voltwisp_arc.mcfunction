scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 70
tag @s add zb.now
execute as @a[distance=..11,gamemode=!creative,gamemode=!spectator,sort=nearest,limit=1] at @s run function zyntra_beasts:foe/voltwisp_hit
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^0.30 ^-0.27 ^1 .05 .05 .05 .05 3
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^-0.21 ^0.04 ^1.8 .05 .05 .05 .05 3
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^-0.26 ^0.22 ^2.6 .05 .05 .05 .05 3
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^0.26 ^-0.29 ^3.4 .05 .05 .05 .05 3
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^0.20 ^0.10 ^4.2 .05 .05 .05 .05 3
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^-0.31 ^0.18 ^5 .05 .05 .05 .05 3
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^-0.13 ^-0.30 ^5.8 .05 .05 .05 .05 3
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^0.34 ^0.15 ^6.6 .05 .05 .05 .05 3
execute positioned ~ ~1.1 ~ facing entity @p[distance=..11,gamemode=!creative,gamemode=!spectator] eyes run particle minecraft:electric_spark ^0.06 ^0.13 ^7.4 .05 .05 .05 .05 3
tag @s remove zb.now
playsound minecraft:entity.lightning_bolt.impact hostile @a[distance=..24] ~ ~ ~ 0.5 1.8
function zyntra_beasts:foe/done
