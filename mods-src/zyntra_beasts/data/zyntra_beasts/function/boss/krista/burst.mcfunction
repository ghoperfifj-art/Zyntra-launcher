execute as @a[distance=..3.1,gamemode=!creative,gamemode=!spectator] run damage @s 8 minecraft:freeze by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=..3.1] run damage @s 4.0 minecraft:freeze by @n[tag=zb.now]
execute as @a[distance=..3.1,gamemode=!creative,gamemode=!spectator] run effect give @s minecraft:slowness 4 5
playsound minecraft:block.glass.break hostile @a[distance=..40] ~ ~ ~ 1.6 0.6
particle minecraft:block{block_state:"minecraft:blue_ice"} ~ ~.6 ~ 1.4 .6 1.4 0 60
summon minecraft:item_display ~0.0 ~ ~0.0 {Tags:["zb.fx","zb.new_fx"],Rotation:[0f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.76f,0f],scale:[2.3f,2.3f,2.3f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_ice"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 18
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 2300
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~1.9 ~ ~0.0 {Tags:["zb.fx","zb.new_fx"],Rotation:[60f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_ice"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 18
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~0.6 ~ ~1.8 {Tags:["zb.fx","zb.new_fx"],Rotation:[120f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_ice"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 18
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~-1.5 ~ ~1.1 {Tags:["zb.fx","zb.new_fx"],Rotation:[180f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_ice"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 18
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~-1.5 ~ ~-1.1 {Tags:["zb.fx","zb.new_fx"],Rotation:[240f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_ice"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 18
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~0.6 ~ ~-1.8 {Tags:["zb.fx","zb.new_fx"],Rotation:[300f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_ice"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 18
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
kill @s
