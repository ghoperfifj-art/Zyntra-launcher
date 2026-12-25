scoreboard players add @s zb.step 1
tag @s add zb.now
function zyntra_beasts:boss/act_by
tag @e[tag=zb.now] remove zb.now
