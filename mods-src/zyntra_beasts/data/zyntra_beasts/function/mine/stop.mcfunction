tag @s remove zb.dig
scoreboard players set @s zb.job 0
scoreboard players set @s zb.si 0
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 30
data merge entity @s {NoAI:0b,Invulnerable:0b,Fire:0s,FallDistance:0f,fall_distance:0d}
scoreboard players operation #mid zb.t = @s zb.id
execute as @e[type=minecraft:marker,tag=zb.goal] if score @s zb.id = #mid zb.t run kill @s
execute on owner run tag @s add zb.to
execute at @s unless block ~ ~ ~ #minecraft:replaceable run tp @s @a[tag=zb.to,limit=1]
tag @a[tag=zb.to] remove zb.to
