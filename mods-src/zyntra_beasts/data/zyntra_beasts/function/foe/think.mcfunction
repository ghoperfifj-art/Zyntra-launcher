execute if entity @s[tag=zb.ice] run return 0
execute if entity @a[distance=..26,limit=1] run function zyntra_beasts:foe/air
execute if score @s zb.job matches 0 if score @s zb.cd > #now zb.t run return 0
execute unless entity @a[distance=..16,gamemode=!creative,gamemode=!spectator,limit=1] run return run function zyntra_beasts:foe/calm
execute if score @s zb.kind matches 9 run return run function zyntra_beasts:foe/shardling
execute if score @s zb.kind matches 10 run return run function zyntra_beasts:foe/cinderling
execute if score @s zb.kind matches 11 run return run function zyntra_beasts:foe/rimeguard
execute if score @s zb.kind matches 12 run return run function zyntra_beasts:foe/rotling
execute if score @s zb.kind matches 13 run return run function zyntra_beasts:foe/voltwisp
