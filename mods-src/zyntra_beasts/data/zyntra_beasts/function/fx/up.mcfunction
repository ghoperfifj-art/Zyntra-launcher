tag @s add zb.up
execute store result storage zyntra_beasts:t s double 0.001 run scoreboard players get @s zb.step
execute store result storage zyntra_beasts:t y double 0.0005 run scoreboard players get @s zb.step
function zyntra_beasts:fx/move with storage zyntra_beasts:t
