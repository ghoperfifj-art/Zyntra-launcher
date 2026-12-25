execute if score #try zb.t matches 8.. run return run scoreboard players set @s zb.spot -1
scoreboard players add #try zb.t 1
scoreboard players add @s zb.spot 1
execute if score @s zb.spot matches 8.. run scoreboard players set @s zb.spot 0
execute store result storage zyntra_beasts:t s int 1 run scoreboard players get @s zb.spot
function zyntra_beasts:body/try_m with storage zyntra_beasts:t
