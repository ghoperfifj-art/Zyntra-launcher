execute if score #pose zb.t matches 1.. run function zyntra_beasts:body/still
execute if score #pose zb.t matches 0 if entity @s[tag=zb.posed] run function zyntra_beasts:body/free
execute if score #hurt zb.t matches 1 if entity @s[tag=!zb.red] run data modify entity @s item.components."minecraft:custom_model_data".colors[0] set value 16740464
execute if score #hurt zb.t matches 0 if entity @s[tag=zb.red] run data modify entity @s item.components."minecraft:custom_model_data".colors[0] set value 16777215
execute if score #hurt zb.t matches 1 run tag @s add zb.red
execute if score #hurt zb.t matches 0 run tag @s remove zb.red
