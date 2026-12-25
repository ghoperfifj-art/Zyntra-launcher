execute if score @s zb.job matches 1 run return run function zyntra_beasts:foe/rotling_puff
execute unless entity @a[distance=..4.5,gamemode=!creative,gamemode=!spectator,limit=1] run return 0
scoreboard players set @s zb.job 1
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:block.fungus.break hostile @a[distance=..20] ~ ~ ~ 1.4 0.6
