tag @s remove zb.guard
tag @s remove zb.miner
execute if score @s zb.mode matches 2 run tag @s add zb.guard
execute if score @s zb.mode matches 3 run tag @s add zb.miner
execute unless score @s zb.mode matches 3 if entity @s[tag=zb.dig] run function zyntra_beasts:mine/stop
execute if score @s zb.mode matches 1 run data modify entity @s Sitting set value 1b
execute unless score @s zb.mode matches 1 run data modify entity @s Sitting set value 0b
