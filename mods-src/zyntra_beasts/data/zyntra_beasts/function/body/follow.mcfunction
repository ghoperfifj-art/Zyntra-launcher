tag @s[tag=!zb.held] add zb.held
execute if entity @s[distance=..0.04,tag=!zb.walk] run return run tp @s ~ ~ ~ ~ 0
execute if entity @s[distance=..0.04] run function zyntra_beasts:body/stand
execute if entity @s[distance=0.04..,tag=!zb.walk,tag=!zb.posed] run tag @s add zb.walk
execute if entity @s[distance=0.18..,tag=zb.walk,tag=!zb.run] run tag @s add zb.run
execute if entity @s[distance=..0.15,tag=zb.run] run tag @s remove zb.run
tp @s ~ ~ ~ ~ 0
