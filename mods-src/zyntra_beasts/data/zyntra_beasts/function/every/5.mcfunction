schedule function zyntra_beasts:every/5 5t replace
execute as @e[tag=zb.pet] at @s run function zyntra_beasts:pet/pulse
execute as @e[tag=zb.fiend,tag=!zb.boss] at @s run function zyntra_beasts:foe/think
execute as @e[tag=zb.boss] at @s run function zyntra_beasts:boss/beat
function zyntra_beasts:boss/bodies
