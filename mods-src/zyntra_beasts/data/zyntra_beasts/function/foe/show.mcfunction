scoreboard players set #pose zb.t 0
execute if score #f zb.t matches 1.. run scoreboard players set #pose zb.t 2
execute if score #pose zb.t matches 0 if score #hurt zb.t matches 0 if entity @s[tag=!zb.busy] run return 0
tag @s remove zb.busy
execute if score #pose zb.t matches 2 run tag @s add zb.busy
execute if score #hurt zb.t matches 1 run tag @s add zb.busy
scoreboard players operation #id zb.t = @s zb.id
execute as @e[type=minecraft:item_display,tag=zb.body,distance=..9] if score @s zb.id = #id zb.t run function zyntra_beasts:body/hold
