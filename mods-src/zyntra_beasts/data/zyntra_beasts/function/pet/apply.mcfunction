scoreboard players operation #l zb.t = @s zb.lvl
scoreboard players remove #l zb.t 1
execute if score @s zb.kind matches 1 run scoreboard players set #hp zb.t 50
execute if score @s zb.kind matches 2 run scoreboard players set #hp zb.t 40
execute if score @s zb.kind matches 3 run scoreboard players set #hp zb.t 48
execute if score @s zb.kind matches 4 run scoreboard players set #hp zb.t 68
execute if score @s zb.kind matches 5 run scoreboard players set #hp zb.t 38
execute if score @s zb.kind matches 6 run scoreboard players set #hp zb.t 40
execute if score @s zb.kind matches 7 run scoreboard players set #hp zb.t 10
execute if score @s zb.kind matches 8 run scoreboard players set #hp zb.t 6
execute if score @s zb.kind matches 1 run scoreboard players set #dmg zb.t 50
execute if score @s zb.kind matches 2 run scoreboard players set #dmg zb.t 75
execute if score @s zb.kind matches 3 run scoreboard players set #dmg zb.t 65
execute if score @s zb.kind matches 4 run scoreboard players set #dmg zb.t 50
execute if score @s zb.kind matches 5 run scoreboard players set #dmg zb.t 65
execute if score @s zb.kind matches 6 run scoreboard players set #dmg zb.t 40
execute if score @s zb.kind matches 7 run scoreboard players set #dmg zb.t 30
execute if score @s zb.kind matches 8 run scoreboard players set #dmg zb.t 30
execute if score @s zb.kind matches 1 run scoreboard players set #speed zb.t 280
execute if score @s zb.kind matches 2 run scoreboard players set #speed zb.t 330
execute if score @s zb.kind matches 3 run scoreboard players set #speed zb.t 305
execute if score @s zb.kind matches 4 run scoreboard players set #speed zb.t 285
execute if score @s zb.kind matches 5 run scoreboard players set #speed zb.t 350
execute if score @s zb.kind matches 6 run scoreboard players set #speed zb.t 300
execute if score @s zb.kind matches 7 run scoreboard players set #speed zb.t 300
execute if score @s zb.kind matches 8 run scoreboard players set #speed zb.t 200
# health: 3 a level and 6 a point
scoreboard players operation #c zb.t = #l zb.t
scoreboard players operation #c zb.t *= #3 zb.t
scoreboard players operation #hp zb.t += #c zb.t
scoreboard players operation #c zb.t = @s zb.vit
scoreboard players operation #c zb.t *= #6 zb.t
scoreboard players operation #hp zb.t += #c zb.t
# damage: 0.4 a level and 1.2 a point
scoreboard players operation #c zb.t = #l zb.t
scoreboard players operation #c zb.t *= #4 zb.t
scoreboard players operation #dmg zb.t += #c zb.t
scoreboard players operation #c zb.t = @s zb.str
scoreboard players operation #c zb.t *= #12 zb.t
scoreboard players operation #dmg zb.t += #c zb.t
scoreboard players operation #c zb.t = #l zb.t
scoreboard players operation #c zb.t *= #2 zb.t
scoreboard players operation #speed zb.t += #c zb.t
# steel, then gold
scoreboard players set @s zb.stage 0
execute if score @s zb.lvl matches 7.. run scoreboard players set @s zb.stage 1
execute if score @s zb.lvl matches 14.. run scoreboard players set @s zb.stage 2
effect clear @s minecraft:resistance
execute if score @s zb.kind matches ..5 if score @s zb.stage matches 1 run effect give @s minecraft:resistance infinite 0 true
execute if score @s zb.kind matches ..5 if score @s zb.stage matches 2 run effect give @s minecraft:resistance infinite 1 true
# below a fifth of its health it lies down instead of dying
scoreboard players operation @s zb.low = #hp zb.t
scoreboard players operation @s zb.low *= #2 zb.t
# mining: how hard, how far, how fast, how much
scoreboard players operation #m zb.t = @s zb.dig
scoreboard players operation #m zb.t *= #2 zb.t
scoreboard players operation #m zb.t += @s zb.lvl
execute if score @s zb.kind matches 1 run scoreboard players add #m zb.t 6
scoreboard players set @s zb.tier 1
execute if score #m zb.t matches 5.. run scoreboard players set @s zb.tier 2
execute if score #m zb.t matches 12.. run scoreboard players set @s zb.tier 3
execute if score #m zb.t matches 0.. run scoreboard players set @s zb.reach 36
execute if score #m zb.t matches 5.. run scoreboard players set @s zb.reach 50
execute if score #m zb.t matches 10.. run scoreboard players set @s zb.reach 69
execute if score #m zb.t matches 16.. run scoreboard players set @s zb.reach 90
execute if score #m zb.t matches 24.. run scoreboard players set @s zb.reach 117
scoreboard players set @s zb.dt 26
scoreboard players operation @s zb.dt -= #m zb.t
execute if score @s zb.dt matches ..4 run scoreboard players set @s zb.dt 5
scoreboard players set @s zb.luck 0
execute if score @s zb.dig matches 3.. run scoreboard players set @s zb.luck 1
execute if score @s zb.dig matches 6.. run scoreboard players set @s zb.luck 2
execute if score @s zb.dig matches 9.. run scoreboard players set @s zb.luck 3
execute if score @s zb.kind matches 1 if score @s zb.stage matches 1.. if score @s zb.luck matches ..2 run scoreboard players add @s zb.luck 1
# the game keeps a tamed wolf's own health at 40 whatever is written there, so the rest is an addition to it
scoreboard players remove #hp zb.t 40
execute if score @s zb.kind matches 7 run scoreboard players add #hp zb.t 30
execute if score @s zb.kind matches 8 run scoreboard players add #hp zb.t 34
execute store result storage zyntra_beasts:t hp int 1 run scoreboard players get #hp zb.t
execute store result storage zyntra_beasts:t dmg double 0.1 run scoreboard players get #dmg zb.t
execute store result storage zyntra_beasts:t speed double 0.001 run scoreboard players get #speed zb.t
function zyntra_beasts:pet/apply_m with storage zyntra_beasts:t
execute if score @s zb.kind matches ..5 run function zyntra_beasts:body/measure
