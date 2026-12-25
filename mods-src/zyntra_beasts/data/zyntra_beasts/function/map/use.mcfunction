advancement revoke @s only zyntra_beasts:map
execute if score @s zb.cd > #now zb.t run return 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 40
execute if items entity @s weapon.mainhand zyntra_beasts:hall_map run return run function zyntra_beasts:map/draw {slot:"weapon.mainhand"}
execute if items entity @s weapon.offhand zyntra_beasts:hall_map run function zyntra_beasts:map/draw {slot:"weapon.offhand"}
