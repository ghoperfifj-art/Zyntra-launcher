execute as @a[distance=..2,gamemode=!creative,gamemode=!spectator] run damage @s 9 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=..2] run damage @s 4.5 minecraft:mob_attack by @n[tag=zb.now]
execute as @a[distance=..2,gamemode=!creative,gamemode=!spectator] run effect give @s minecraft:slowness 2 4
playsound minecraft:block.mangrove_roots.break hostile @a[distance=..40] ~ ~ ~ 1.6 0.6
particle minecraft:block{block_state:"minecraft:mangrove_roots"} ~ ~.2 ~ 0.9 .1 0.9 .1 40
summon minecraft:item_display ~0.0 ~ ~0.0 {Tags:["zb.fx","zb.new_fx"],Rotation:[0f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-2.64f,0f],scale:[2.2f,2.2f,2.2f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_root"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 14
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 2200
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~1.2 ~ ~0.5 {Tags:["zb.fx","zb.new_fx"],Rotation:[70f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_root"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 14
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~-0.5 ~ ~1.2 {Tags:["zb.fx","zb.new_fx"],Rotation:[140f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_root"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 14
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~-1.2 ~ ~-0.5 {Tags:["zb.fx","zb.new_fx"],Rotation:[210f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_root"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 14
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
summon minecraft:item_display ~0.5 ~ ~-1.2 {Tags:["zb.fx","zb.new_fx"],Rotation:[280f,0f],teleport_duration:0,interpolation_duration:3,view_range:1.2f,item_display:"none",brightness:{sky:15,block:12},transformation:{translation:[0f,-1.80f,0f],scale:[1.5f,1.5f,1.5f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/spike_root"}}}
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.wait 14
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_fx] zb.step 1500
tag @e[type=minecraft:item_display,tag=zb.new_fx] remove zb.new_fx
kill @s
