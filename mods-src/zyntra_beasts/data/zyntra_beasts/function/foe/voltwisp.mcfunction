execute if score @s zb.job matches 1 run return run function zyntra_beasts:foe/voltwisp_arc
execute unless entity @a[distance=..10,gamemode=!creative,gamemode=!spectator,limit=1] run return 0
scoreboard players set @s zb.job 1
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:block.trial_spawner.about_to_spawn_item hostile @a[distance=..20] ~ ~ ~ 1 1.6
