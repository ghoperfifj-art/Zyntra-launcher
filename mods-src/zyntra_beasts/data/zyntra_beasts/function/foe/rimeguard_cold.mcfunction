scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 30
execute as @a[distance=..3,gamemode=!creative,gamemode=!spectator] run effect give @s minecraft:slowness 2 1
particle minecraft:snowflake ~ ~1 ~ 1.2 .6 1.2 .03 18
