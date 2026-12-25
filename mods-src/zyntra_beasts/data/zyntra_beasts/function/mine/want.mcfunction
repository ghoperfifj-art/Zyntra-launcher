scoreboard players set #w zb.t 1
execute if block ~ ~ ~ #minecraft:needs_iron_tool run scoreboard players set #w zb.t 2
execute if block ~ ~ ~ #minecraft:needs_diamond_tool run scoreboard players set #w zb.t 3
execute if score #w zb.t > #tier zb.t run return fail
execute if score #rare zb.t matches 1 if score #w zb.t matches 1 run return fail
execute if score #rare zb.t matches 1 if block ~ ~ ~ #minecraft:redstone_ores run return fail
execute align xyz positioned ~.5 ~.5 ~.5 if entity @e[type=minecraft:marker,tag=zb.goal,distance=..0.5,limit=1] run return fail
return 1
