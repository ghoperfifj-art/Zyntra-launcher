tag @s add zb.posed
tag @s remove zb.walk
tag @s remove zb.run
execute store result entity @s item.components."minecraft:custom_model_data".floats[0] float 1 run scoreboard players get #f zb.t
