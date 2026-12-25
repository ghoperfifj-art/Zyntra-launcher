execute store result storage zyntra_beasts:t k int 1 run scoreboard players get @s zb.kind
execute store result storage zyntra_beasts:t s int 1 run scoreboard players get @s zb.spot
execute if score @s zb.spot matches -1 run return run function zyntra_beasts:body/place
function zyntra_beasts:body/crowd_m with storage zyntra_beasts:t
