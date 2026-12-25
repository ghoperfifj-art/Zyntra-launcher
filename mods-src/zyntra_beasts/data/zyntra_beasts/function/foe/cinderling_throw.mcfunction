scoreboard players set @s zb.job 2
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 55
scoreboard players set @s zb.pose 11
function zyntra_beasts:foe/hold
execute positioned ~ ~1.7 ~ facing entity @p[distance=..24,gamemode=!creative,gamemode=!spectator] eyes rotated ~-4 ~ positioned ^ ^ ^.9 run function zyntra_beasts:shot/ember
execute positioned ~ ~1.7 ~ facing entity @p[distance=..24,gamemode=!creative,gamemode=!spectator] eyes rotated ~5 ~ positioned ^ ^ ^.9 run function zyntra_beasts:shot/ember
playsound minecraft:entity.blaze.shoot hostile @a[distance=..24] ~ ~ ~ 1 1.1
