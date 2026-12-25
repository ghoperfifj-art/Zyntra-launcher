scoreboard players operation #id zb.t = @s zb.id
scoreboard players set #some zb.t 0
execute as @e[type=minecraft:item_display,tag=zb.body] if score @s zb.id = #id zb.t run function zyntra_beasts:body/found
execute if score #some zb.t matches 0 run function zyntra_beasts:body/make
scoreboard players set #some zb.t 0
