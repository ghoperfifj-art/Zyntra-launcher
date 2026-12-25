scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 80
scoreboard players operation @s zb.cd -= @s zb.lvl
tag @s add zb.fighter
# half as strong again as its bite: a foe just bitten feels only what a new blow has over the last one
execute store result storage zyntra_beasts:t blow double 0.1 run attribute @s minecraft:attack_damage get 15
execute if score @s zb.kind matches 5 store result storage zyntra_beasts:t blow double 0.1 run attribute @s minecraft:attack_damage get 12
execute if score @s zb.kind matches 1 run function zyntra_beasts:fight/gift_1
execute if score @s zb.kind matches 2 run function zyntra_beasts:fight/gift_2
execute if score @s zb.kind matches 3 run function zyntra_beasts:fight/gift_3
execute if score @s zb.kind matches 4 run function zyntra_beasts:fight/gift_4
execute if score @s zb.kind matches 5 run function zyntra_beasts:fight/gift_5
execute if score @s zb.kind matches 6 run function zyntra_beasts:fight/gift_6
tag @s remove zb.fighter
