execute store result score #age zb.t run data get entity @s Age
execute if score #age zb.t matches ..-1 run return 0
tag @s remove zb.cub
function zyntra_beasts:body/measure
