scoreboard players operation #l zb.t = @s zb.lvl
scoreboard players remove #l zb.t 1
scoreboard players set #size zb.t 0
scoreboard players set #c zb.t 0
execute if score @s zb.kind matches 1 run scoreboard players set #size zb.t 1200
execute if score @s zb.kind matches 1 run scoreboard players set #c zb.t 20
execute if score @s zb.kind matches 2 run scoreboard players set #size zb.t 1029
execute if score @s zb.kind matches 2 run scoreboard players set #c zb.t 17
execute if score @s zb.kind matches 3 run scoreboard players set #size zb.t 1143
execute if score @s zb.kind matches 3 run scoreboard players set #c zb.t 19
execute if score @s zb.kind matches 4 run scoreboard players set #size zb.t 1000
execute if score @s zb.kind matches 4 run scoreboard players set #c zb.t 16
execute if score @s zb.kind matches 5 run scoreboard players set #size zb.t 1029
execute if score @s zb.kind matches 5 run scoreboard players set #c zb.t 17
execute if score @s zb.kind matches 9 run scoreboard players set #size zb.t 1010
execute if score @s zb.kind matches 10 run scoreboard players set #size zb.t 1304
execute if score @s zb.kind matches 11 run scoreboard players set #size zb.t 1808
execute if score @s zb.kind matches 12 run scoreboard players set #size zb.t 1208
execute if score @s zb.kind matches 13 run scoreboard players set #size zb.t 1401
execute if score @s zb.kind matches 14 run scoreboard players set #size zb.t 4171
execute if score @s zb.kind matches 15 run scoreboard players set #size zb.t 4011
execute if score @s zb.kind matches 16 run scoreboard players set #size zb.t 3145
execute if score @s zb.kind matches 17 run scoreboard players set #size zb.t 3740
execute if score @s zb.kind matches 18 run scoreboard players set #size zb.t 3300
scoreboard players operation #c zb.t *= #l zb.t
scoreboard players operation #size zb.t += #c zb.t
execute if entity @s[tag=zb.cub] run scoreboard players operation #size zb.t /= #2 zb.t
scoreboard players operation #stage zb.t = @s zb.stage
scoreboard players operation #id zb.t = @s zb.id
execute as @e[type=minecraft:item_display,tag=zb.body] if score @s zb.id = #id zb.t run function zyntra_beasts:body/size
