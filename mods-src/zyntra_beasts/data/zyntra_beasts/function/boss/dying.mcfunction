scoreboard players add @s zb.step 1
particle minecraft:end_rod ~ ~2 ~ 1.4 1.6 1.4 .05 14
particle minecraft:large_smoke ~ ~1.2 ~ 1.4 1 1.4 .02 12
execute if score @s zb.step matches 3 run particle minecraft:explosion ~ ~2 ~ 1.4 1.4 1.4 0 6
execute if score @s zb.step matches 6 run particle minecraft:explosion ~ ~2 ~ 1.4 1.4 1.4 0 10
execute if score @s zb.step matches 9.. run function zyntra_beasts:boss/last
