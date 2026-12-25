scoreboard players set #some zb.t 0
execute if function zyntra_beasts:pet/health run return 0
scoreboard players set #prey zb.t 0
scoreboard players set #reach zb.t 0
execute on target if entity @s[type=!minecraft:player] run function zyntra_beasts:fight/prey
execute if entity @s[tag=zb.hunting] unless score #prey zb.t = @s zb.prey run function zyntra_beasts:fight/over
execute if score #prey zb.t matches 0 run return 0
tag @s add zb.hunting
scoreboard players operation @s zb.prey = #prey zb.t
scoreboard players operation @s zb.hunt = #worth zb.t
execute if score #reach zb.t matches 1 unless score @s zb.cd > #now zb.t run function zyntra_beasts:fight/gift
