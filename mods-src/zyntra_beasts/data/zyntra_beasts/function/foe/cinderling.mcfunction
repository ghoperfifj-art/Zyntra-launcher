execute if score @s zb.job matches 1 run return run function zyntra_beasts:foe/cinderling_throw
execute if score @s zb.job matches 2 run return run function zyntra_beasts:foe/done
execute unless entity @a[distance=3.4..16,gamemode=!creative,gamemode=!spectator,limit=1] run return 0
scoreboard players set @s zb.job 1
execute facing entity @p[distance=..48,gamemode=!creative,gamemode=!spectator] feet run tp @s ~ ~ ~ ~ 0
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:item.firecharge.use hostile @a[distance=..24] ~ ~ ~ 0.8 0.8
