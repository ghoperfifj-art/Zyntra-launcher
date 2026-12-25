execute unless score @s zb.heal < #now zb.t run return 0
tag @s remove zb.heal
execute store result entity @s Health float 1 run attribute @s minecraft:max_health get 1
