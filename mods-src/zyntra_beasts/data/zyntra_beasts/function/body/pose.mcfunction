scoreboard players set #some zb.t 0
scoreboard players set #pose zb.t 0
scoreboard players set #hurt zb.t 0
execute store result score #sit zb.t run data get entity @s Sitting
execute store result score #h zb.t run data get entity @s HurtTime
execute if score #h zb.t matches 1.. run scoreboard players set #hurt zb.t 1
execute if entity @s[tag=zb.dig] run scoreboard players set #pose zb.t 3
execute if score #pose zb.t matches 0 on target if entity @s[distance=..3.4] run scoreboard players set #pose zb.t 2
execute if score #sit zb.t matches 1 run scoreboard players set #pose zb.t 1
tag @s remove zb.sits
execute if score #pose zb.t matches 1 run tag @s add zb.sits
tag @s remove zb.busy
execute if score #pose zb.t matches 2..3 run tag @s add zb.busy
execute if score #hurt zb.t matches 1 run tag @s add zb.busy
scoreboard players set #f zb.t 0
execute if score #pose zb.t matches 1 run scoreboard players set #f zb.t 9
execute if score #pose zb.t matches 2 run scoreboard players set #f zb.t 10
execute if score #pose zb.t matches 3 run scoreboard players set #f zb.t 12
execute if score #pose zb.t matches 2..3 run scoreboard players operation #f zb.t += #beat zb.t
scoreboard players operation #id zb.t = @s zb.id
execute as @e[type=minecraft:item_display,tag=zb.body,distance=..7] if score @s zb.id = #id zb.t run function zyntra_beasts:body/hold
