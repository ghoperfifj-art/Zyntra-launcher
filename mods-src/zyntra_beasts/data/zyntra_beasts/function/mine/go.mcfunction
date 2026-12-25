execute as @e[type=minecraft:marker,tag=zb.goal,distance=..60] if score @s zb.id = #id zb.t run tag @s add zb.aim
execute unless entity @e[type=minecraft:marker,tag=zb.aim,limit=1] run return run scoreboard players set @s zb.job 0
execute if entity @e[type=minecraft:marker,tag=zb.aim,distance=..1.3] run function zyntra_beasts:mine/reach
execute if score @s zb.job matches 1 run tp @s ~ ~ ~ facing entity @n[type=minecraft:marker,tag=zb.aim]
execute if score @s zb.job matches 1 at @s run tp @s ^ ^ ^.45
execute if score @s zb.job matches 1 at @s unless block ~ ~ ~ #minecraft:replaceable run function zyntra_beasts:mine/dust
tag @e[type=minecraft:marker,tag=zb.aim] remove zb.aim
