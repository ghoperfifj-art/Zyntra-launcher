# the zombie in it neither picks things up, nor is a child, nor burns by day, nor turns into a drowned one
tag @s add zb.fiend
data merge entity @s {CanPickUpLoot:0b,IsBaby:0b,CanBreakDoors:0b}
data modify entity @s equipment set value {head:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"zyntra_beasts:none"}}}
data modify entity @s drop_chances set value {head:0.0f}
scoreboard players set @s zb.pose 0
scoreboard players set @s zb.job 0
scoreboard players set @s zb.step 0
scoreboard players set @s zb.phase 1
scoreboard players set @s zb.si 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 40
execute if score @s zb.kind matches 14.. run function zyntra_beasts:boss/dress
execute if entity @s[type=zyntra_beasts:cinderling] run effect give @s minecraft:fire_resistance infinite 0 true
execute if entity @s[type=zyntra_beasts:ignar] run effect give @s minecraft:fire_resistance infinite 0 true
