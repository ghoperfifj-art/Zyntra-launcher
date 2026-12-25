particle minecraft:snowflake ~ ~.8 ~ .3 .5 .3 .05 40
effect give @s minecraft:slowness 5 2
execute if entity @s[tag=zb.boss] run return 0
execute if data entity @s {NoAI:1b} run return 0
tag @s add zb.ice
scoreboard players operation @s zb.faint = #now zb.t
scoreboard players add @s zb.faint 40
particle minecraft:block{block_state:"minecraft:ice"} ~ ~.9 ~ .35 .6 .35 0 24
data merge entity @s {NoAI:1b,TicksFrozen:200}
