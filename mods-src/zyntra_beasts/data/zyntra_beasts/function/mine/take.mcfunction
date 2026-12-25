scoreboard players operation #luck zb.t = @s zb.luck
scoreboard players operation #tier zb.t = @s zb.tier
scoreboard players operation #rare zb.t = @s zb.rare
scoreboard players set #add zb.t 0
scoreboard players set #more zb.t 0
execute as @e[type=minecraft:marker,tag=zb.goal,distance=..4] if score @s zb.id = #id zb.t at @s run function zyntra_beasts:mine/ore
scoreboard players set @s zb.job 0
execute if score #more zb.t matches 1 run scoreboard players set @s zb.job 1
execute if score #add zb.t matches 1.. run function zyntra_beasts:pet/gain
execute if score #add zb.t matches 1.. run function zyntra_beasts:pet/tell
