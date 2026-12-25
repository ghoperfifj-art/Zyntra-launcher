advancement revoke @s only zyntra_beasts:map
execute if score @s zb.cd > #now zb.t run return 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 40
execute unless items entity @s weapon.mainhand zyntra_beasts:hall_map unless items entity @s weapon.offhand zyntra_beasts:hall_map run return 0
execute at @s store result score #ok zb.t run loot give @s loot zyntra_beasts:maps/hall
execute if score #ok zb.t matches 0 run return run title @s actionbar {translate:"zyntra_beasts.say.nomap",color:"gray"}
clear @s zyntra_beasts:hall_map 1
playsound minecraft:ui.cartography_table.take_result player @s ~ ~ ~ 1 1
title @s actionbar {translate:"zyntra_beasts.say.map",color:"gold"}
