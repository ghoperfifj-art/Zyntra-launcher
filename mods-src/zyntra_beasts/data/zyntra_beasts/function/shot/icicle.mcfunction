summon minecraft:item_display ~ ~ ~ {Tags:["zb.shot","zb.s_icicle","zb.new_shot"],teleport_duration:1,view_range:1.2f,item_display:"none",brightness:{sky:15,block:15},transformation:{translation:[0f,0f,0f],scale:[0.9f,0.9f,0.9f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:fx/icicle"}}}
tp @e[type=minecraft:item_display,tag=zb.new_shot] ~ ~ ~ ~ ~
scoreboard players set @e[type=minecraft:item_display,tag=zb.new_shot] zb.wait 50
tag @e[type=minecraft:item_display,tag=zb.new_shot] remove zb.new_shot
