execute if entity @a[distance=..3,gamemode=!creative,gamemode=!spectator,limit=1] run return run function zyntra_beasts:foe/rimeguard_cold
execute unless entity @a[distance=3..8,gamemode=!creative,gamemode=!spectator,limit=1] run return 0
execute unless entity @s[nbt={OnGround:1b}] run return 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 90
scoreboard players set #along zb.t 1050
data modify storage zyntra_beasts:t vy set value 0.22
function zyntra_beasts:foe/leap
playsound minecraft:item.trident.riptide_1 hostile @a[distance=..20] ~ ~ ~ 0.7 0.8
particle minecraft:snowflake ~ ~.8 ~ .5 .6 .5 .05 24
