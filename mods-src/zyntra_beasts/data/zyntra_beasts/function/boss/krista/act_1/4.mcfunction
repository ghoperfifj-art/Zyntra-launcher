execute facing entity @p[distance=..48,gamemode=!creative,gamemode=!spectator] feet run tp @s ~ ~ ~ ~ 0
execute positioned ~ ~3 ~ facing entity @p[distance=..32,gamemode=!creative,gamemode=!spectator] eyes rotated ~-14 ~ positioned ^ ^ ^1.4 run function zyntra_beasts:shot/icicle
execute positioned ~ ~3 ~ facing entity @p[distance=..32,gamemode=!creative,gamemode=!spectator] eyes rotated ~14 ~ positioned ^ ^ ^1.4 run function zyntra_beasts:shot/icicle
playsound minecraft:block.glass.break hostile @a[distance=..40] ~ ~ ~ 1 1.7
