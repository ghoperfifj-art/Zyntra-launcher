scoreboard players operation #was zb.t = @s zb.prey
scoreboard players set #alive zb.t 0
execute as @e[tag=zb.prey] if score @s zb.id = #was zb.t run scoreboard players set #alive zb.t 1
execute if score #alive zb.t matches 0 run function zyntra_beasts:fight/won
tag @s remove zb.hunting
scoreboard players set @s zb.hunt 0
scoreboard players set @s zb.prey 0
