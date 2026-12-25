execute if entity @s[type=zyntra_beasts:shardling] if function zyntra_beasts:foe/shallow run return run function zyntra_beasts:foe/away
effect give @s minecraft:invisibility infinite 0 true
execute unless score @s zb.id matches 1.. run function zyntra_beasts:new_id
execute if entity @s[type=zyntra_beasts:stonemaw] run scoreboard players set @s zb.kind 1
execute if entity @s[type=zyntra_beasts:firemane] run scoreboard players set @s zb.kind 2
execute if entity @s[type=zyntra_beasts:frostfang] run scoreboard players set @s zb.kind 3
execute if entity @s[type=zyntra_beasts:woodward] run scoreboard players set @s zb.kind 4
execute if entity @s[type=zyntra_beasts:stormwing] run scoreboard players set @s zb.kind 5
execute if entity @s[type=zyntra_beasts:shardling] run scoreboard players set @s zb.kind 9
execute if entity @s[type=zyntra_beasts:cinderling] run scoreboard players set @s zb.kind 10
execute if entity @s[type=zyntra_beasts:rimeguard] run scoreboard players set @s zb.kind 11
execute if entity @s[type=zyntra_beasts:rotling] run scoreboard players set @s zb.kind 12
execute if entity @s[type=zyntra_beasts:voltwisp] run scoreboard players set @s zb.kind 13
execute if entity @s[type=zyntra_beasts:gromm] run scoreboard players set @s zb.kind 14
execute if entity @s[type=zyntra_beasts:ignar] run scoreboard players set @s zb.kind 15
execute if entity @s[type=zyntra_beasts:krista] run scoreboard players set @s zb.kind 16
execute if entity @s[type=zyntra_beasts:rotroot] run scoreboard players set @s zb.kind 17
execute if entity @s[type=zyntra_beasts:voltar] run scoreboard players set @s zb.kind 18
execute unless score @s zb.lvl matches 1.. run scoreboard players set @s zb.lvl 1
scoreboard players add @s zb.stage 0
execute store result score #age zb.t run data get entity @s Age
execute if score #age zb.t matches ..-1 run tag @s add zb.cub
tag @s add zb.dressed
scoreboard players set @s zb.spot -1
function zyntra_beasts:body/lost
function zyntra_beasts:body/crowd
execute if score @s zb.kind matches 9.. run function zyntra_beasts:foe/dress
