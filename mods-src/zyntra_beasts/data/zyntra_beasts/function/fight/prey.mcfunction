execute unless score @s zb.id matches 1.. run function zyntra_beasts:new_id
tag @s add zb.prey
scoreboard players operation #prey zb.t = @s zb.id
execute store result score #worth zb.t run attribute @s minecraft:max_health get 1
execute if entity @s[distance=..4] run scoreboard players set #reach zb.t 1
