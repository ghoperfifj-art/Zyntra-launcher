summon minecraft:marker ~.5 ~.5 ~.5 {Tags:["zb.goal","zb.new"]}
scoreboard players operation @e[type=minecraft:marker,tag=zb.new] zb.id = #id zb.t
tag @e[type=minecraft:marker,tag=zb.new] remove zb.new
scoreboard players set #found zb.t 1
