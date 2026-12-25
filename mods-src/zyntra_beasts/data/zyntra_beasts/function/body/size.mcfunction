execute store result storage zyntra_beasts:t s double 0.001 run scoreboard players get #size zb.t
execute store result storage zyntra_beasts:t y double 0.0005 run scoreboard players get #size zb.t
execute store result entity @s item.components."minecraft:custom_model_data".floats[1] float 1 run scoreboard players get #stage zb.t
function zyntra_beasts:body/size_m with storage zyntra_beasts:t
