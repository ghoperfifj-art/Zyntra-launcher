function zyntra_beasts:pet/name
execute store result storage zyntra_beasts:w lvl int 1 run scoreboard players get @s zb.lvl
execute store result storage zyntra_beasts:w xp int 1 run scoreboard players get @s zb.xp
execute store result storage zyntra_beasts:w need int 1 run scoreboard players get @s zb.need
execute store result storage zyntra_beasts:w pts int 1 run scoreboard players get @s zb.pts
execute store result storage zyntra_beasts:w str int 1 run scoreboard players get @s zb.str
execute store result storage zyntra_beasts:w vit int 1 run scoreboard players get @s zb.vit
execute store result storage zyntra_beasts:w dig int 1 run scoreboard players get @s zb.dig
execute store result score #h zb.t run data get entity @s Health 1
execute store result score #m zb.t run attribute @s minecraft:max_health get 1
execute store result storage zyntra_beasts:w hp int 1 run scoreboard players get #h zb.t
execute store result storage zyntra_beasts:w max int 1 run scoreboard players get #m zb.t
execute store result score #d zb.t run attribute @s minecraft:attack_damage get 100
scoreboard players add #d zb.t 5
scoreboard players operation #d zb.t /= #10 zb.t
scoreboard players operation #e zb.t = #d zb.t
scoreboard players operation #e zb.t %= #10 zb.t
scoreboard players operation #d zb.t /= #10 zb.t
execute store result storage zyntra_beasts:w dmg int 1 run scoreboard players get #d zb.t
execute store result storage zyntra_beasts:w dmg1 int 1 run scoreboard players get #e zb.t
execute if score @s zb.stage matches 0 run data modify storage zyntra_beasts:w arm set value 0
execute if score @s zb.stage matches 1 run data modify storage zyntra_beasts:w arm set value 20
execute if score @s zb.stage matches 2 run data modify storage zyntra_beasts:w arm set value 40
execute if score @s zb.kind matches 6.. run data modify storage zyntra_beasts:w arm set value 0
scoreboard players operation #h zb.t *= #20 zb.t
scoreboard players operation #h zb.t /= #m zb.t
execute if score #h zb.t matches 21.. run scoreboard players set #h zb.t 20
execute store result storage zyntra_beasts:t h int 1 run scoreboard players get #h zb.t
scoreboard players operation #x zb.t = @s zb.xp
scoreboard players operation #x zb.t *= #20 zb.t
scoreboard players operation #x zb.t /= @s zb.need
execute if score #x zb.t matches 21.. run scoreboard players set #x zb.t 20
execute store result storage zyntra_beasts:t x int 1 run scoreboard players get #x zb.t
scoreboard players operation #g zb.t = @s zb.kind
scoreboard players operation #g zb.t *= #3 zb.t
scoreboard players operation #g zb.t += @s zb.stage
execute if score @s zb.kind matches 6.. run scoreboard players operation #g zb.t -= @s zb.stage
execute store result storage zyntra_beasts:t g int 1 run scoreboard players get #g zb.t
execute store result storage zyntra_beasts:t k int 1 run scoreboard players get @s zb.kind
function zyntra_beasts:window/read_m with storage zyntra_beasts:t
execute if score @s zb.reach matches 36 run data modify storage zyntra_beasts:w see set value 8
execute if score @s zb.reach matches 50 run data modify storage zyntra_beasts:w see set value 9
execute if score @s zb.reach matches 69 run data modify storage zyntra_beasts:w see set value 10
execute if score @s zb.reach matches 90 run data modify storage zyntra_beasts:w see set value 11
execute if score @s zb.reach matches 117 run data modify storage zyntra_beasts:w see set value 12
data modify storage zyntra_beasts:w p1 set value ""
data modify storage zyntra_beasts:w p2 set value ""
data modify storage zyntra_beasts:w p3 set value ""
data modify storage zyntra_beasts:w p4 set value ""
data modify storage zyntra_beasts:w p6 set value ""
data modify storage zyntra_beasts:w p7 set value ""
execute if score @s zb.mode matches 0 run data modify storage zyntra_beasts:w p1 set value ""
execute if score @s zb.mode matches 2 run data modify storage zyntra_beasts:w p2 set value ""
execute if score @s zb.mode matches 3 run data modify storage zyntra_beasts:w p3 set value ""
execute if score @s zb.mode matches 1 run data modify storage zyntra_beasts:w p4 set value ""
data modify storage zyntra_beasts:w l2 set value "defend.tip"
execute if score @s zb.kind matches 7.. run data modify storage zyntra_beasts:w p2 set value ""
execute if score @s zb.kind matches 7.. run data modify storage zyntra_beasts:w l2 set value "defend.no"
data modify storage zyntra_beasts:w l6 set value "any"
execute if score @s zb.rare matches 1 run data modify storage zyntra_beasts:w l6 set value "rare"
execute if score @s zb.rare matches 1 run data modify storage zyntra_beasts:w p6 set value ""
execute if score @s zb.pts matches 1.. run data modify storage zyntra_beasts:w p7 set value ""
