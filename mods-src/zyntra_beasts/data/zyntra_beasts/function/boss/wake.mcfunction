tag @s remove zb.sleep
data merge entity @s {Invulnerable:0b,Silent:0b}
scoreboard players set @s zb.phase 1
scoreboard players set @s zb.job 9
scoreboard players set @s zb.step 0
scoreboard players set @s zb.quiet 0
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 300
# half as much health again for every further player
execute store result score #n zb.t if entity @a[distance=..48,gamemode=!spectator]
execute if score #n zb.t matches 5.. run scoreboard players set #n zb.t 5
scoreboard players remove #n zb.t 1
execute store result storage zyntra_beasts:t n double 0.5 run scoreboard players get #n zb.t
function zyntra_beasts:boss/party with storage zyntra_beasts:t
tag @s add zb.heal
function zyntra_beasts:foe/hold
execute if score @s zb.kind matches 14 run return run function zyntra_beasts:boss/gromm/rise
execute if score @s zb.kind matches 15 run return run function zyntra_beasts:boss/ignar/rise
execute if score @s zb.kind matches 16 run return run function zyntra_beasts:boss/krista/rise
execute if score @s zb.kind matches 17 run return run function zyntra_beasts:boss/rotroot/rise
execute if score @s zb.kind matches 18 run return run function zyntra_beasts:boss/voltar/rise
