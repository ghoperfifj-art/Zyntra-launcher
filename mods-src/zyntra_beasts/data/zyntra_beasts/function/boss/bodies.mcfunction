execute as @e[type=minecraft:item_display,tag=zb.dying] at @s run function zyntra_beasts:boss/dying
execute as @e[type=minecraft:item_display,tag=zb.bb,tag=!zb.held,tag=!zb.dying] at @s run function zyntra_beasts:boss/gone
tag @e[type=minecraft:item_display,tag=zb.bb,tag=zb.held,tag=!zb.dying] remove zb.held
