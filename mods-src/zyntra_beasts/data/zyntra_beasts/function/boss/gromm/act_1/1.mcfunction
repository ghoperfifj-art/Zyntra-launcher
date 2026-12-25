data modify entity @s NoAI set value 1b
execute facing entity @p[distance=..48,gamemode=!creative,gamemode=!spectator] feet run tp @s ~ ~ ~ ~ 0
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:entity.warden.attack_impact hostile @a[distance=..40] ~ ~ ~ 1.6 0.5
function zyntra_beasts:fx/ring/teal_5_5
