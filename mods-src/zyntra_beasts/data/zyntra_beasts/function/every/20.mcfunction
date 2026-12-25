schedule function zyntra_beasts:every/20 20t replace
execute as @e[type=zyntra_beasts:stonemaw,tag=!zb.pet] if data entity @s Owner at @s run function zyntra_beasts:pet/adopt
execute as @e[type=zyntra_beasts:firemane,tag=!zb.pet] if data entity @s Owner at @s run function zyntra_beasts:pet/adopt
execute as @e[type=zyntra_beasts:frostfang,tag=!zb.pet] if data entity @s Owner at @s run function zyntra_beasts:pet/adopt
execute as @e[type=zyntra_beasts:woodward,tag=!zb.pet] if data entity @s Owner at @s run function zyntra_beasts:pet/adopt
execute as @e[type=zyntra_beasts:stormwing,tag=!zb.pet] if data entity @s Owner at @s run function zyntra_beasts:pet/adopt
execute as @e[type=minecraft:wolf,tag=!zb.pet] if data entity @s Owner at @s run function zyntra_beasts:pet/adopt
execute as @e[type=minecraft:cat,tag=!zb.pet] if data entity @s Owner at @s run function zyntra_beasts:pet/adopt
execute as @e[type=minecraft:parrot,tag=!zb.pet] if data entity @s Owner at @s run function zyntra_beasts:pet/adopt
# a body that nobody has moved for a second has lost its beast
execute as @e[type=minecraft:item_display,tag=zb.body,tag=!zb.held,tag=!zb.bb] at @s run function zyntra_beasts:body/orphan
tag @e[type=minecraft:item_display,tag=zb.body,tag=zb.held,tag=!zb.bb] remove zb.held
execute as @e[tag=zb.dressed] at @s run function zyntra_beasts:body/crowd
execute as @e[type=minecraft:marker,tag=zb.lair] at @s run function zyntra_beasts:lair/look
