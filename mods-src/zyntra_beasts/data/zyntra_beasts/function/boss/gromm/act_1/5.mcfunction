scoreboard players set @s zb.pose 11
function zyntra_beasts:foe/hold
execute as @a[distance=..5.6,gamemode=!creative,gamemode=!spectator] run damage @s 11 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=..5.6] run damage @s 5.5 minecraft:mob_attack by @n[tag=zb.now]
execute as @a[distance=..5.6,gamemode=!creative,gamemode=!spectator] run effect give @s minecraft:levitation 1 8 true
playsound minecraft:entity.generic.explode hostile @a[distance=..40] ~ ~ ~ 1.6 0.7
particle minecraft:explosion ~ ~.6 ~ 2 .3 2 0 8
particle minecraft:block{block_state:"minecraft:deepslate"} ~ ~.2 ~ 3 .1 3 .1 90
summon minecraft:item_display ~4.4 ~ ~0.0 {Tags:["zb.fx","zb.new_fx"],Rotation:[0f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.04f,0f],scale:[1.7f,1.7f,1.7f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_teal"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 16
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1700
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~2.7 ~ ~3.4 {Tags:["zb.fx","zb.new_fx"],Rotation:[47f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.40f,0f],scale:[2.0f,2.0f,2.0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_teal"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 16
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 2000
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~-1.0 ~ ~4.3 {Tags:["zb.fx","zb.new_fx"],Rotation:[94f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.04f,0f],scale:[1.7f,1.7f,1.7f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_teal"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 16
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1700
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~-4.0 ~ ~1.9 {Tags:["zb.fx","zb.new_fx"],Rotation:[141f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.40f,0f],scale:[2.0f,2.0f,2.0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_teal"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 16
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 2000
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~-4.0 ~ ~-1.9 {Tags:["zb.fx","zb.new_fx"],Rotation:[188f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.04f,0f],scale:[1.7f,1.7f,1.7f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_teal"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 16
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1700
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~-1.0 ~ ~-4.3 {Tags:["zb.fx","zb.new_fx"],Rotation:[235f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.40f,0f],scale:[2.0f,2.0f,2.0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_teal"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 16
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 2000
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~2.7 ~ ~-3.4 {Tags:["zb.fx","zb.new_fx"],Rotation:[282f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.04f,0f],scale:[1.7f,1.7f,1.7f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_teal"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 16
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1700
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
