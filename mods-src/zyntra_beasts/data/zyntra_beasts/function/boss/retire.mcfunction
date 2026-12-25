scoreboard players set @s zb.quiet 0
function zyntra_beasts:boss/home
tag @s add zb.heal
function zyntra_beasts:boss/healing
execute at @s run function zyntra_beasts:boss/lie
