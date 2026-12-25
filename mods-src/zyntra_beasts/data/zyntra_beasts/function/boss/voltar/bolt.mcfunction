execute as @a[distance=..2,gamemode=!creative,gamemode=!spectator] run damage @s 9 minecraft:lightning_bolt by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=..2] run damage @s 4.5 minecraft:lightning_bolt by @n[tag=zb.now]
summon minecraft:item_display ~ ~ ~ {Tags:["zb.fx","zb.new_fx"],Rotation:[0f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-7.80f,0f],scale:[6.5f,6.5f,6.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/bolt"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 4
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 6500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
particle minecraft:electric_spark ~ ~.4 ~ .8 .4 .8 .6 50
particle minecraft:end_rod ~ ~1 ~ .3 1.2 .3 .12 24
playsound minecraft:entity.lightning_bolt.thunder hostile @a[distance=..48] ~ ~ ~ 1.4 1.3
playsound minecraft:entity.lightning_bolt.impact hostile @a[distance=..32] ~ ~ ~ 1 1.2
kill @s
