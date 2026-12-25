scoreboard players operation #den zb.t = @s zb.den
tag @s add zb.back
execute as @e[type=minecraft:marker,tag=zb.lair] if score @s zb.den = #den zb.t run tp @e[tag=zb.back] @s
tag @s remove zb.back
execute at @s run particle minecraft:poof ~ ~2 ~ 1 1.6 1 .05 60
