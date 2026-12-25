execute if score @s zb.faint > #now zb.t run return run particle minecraft:snowflake ~ ~.9 ~ .3 .6 .3 .01 4
tag @s remove zb.ice
data modify entity @s NoAI set value 0b
