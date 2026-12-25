scoreboard players set @s zb.pose 11
function zyntra_beasts:foe/hold
execute as @e[type=minecraft:marker,tag=zb.mk_rotroot] at @s run function zyntra_beasts:boss/rotroot/burst
