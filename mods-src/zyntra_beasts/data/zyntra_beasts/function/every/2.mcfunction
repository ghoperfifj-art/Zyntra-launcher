schedule function zyntra_beasts:every/2 2t replace
execute unless entity @e[type=minecraft:item_display,tag=zb.body,tag=zb.walk,limit=1] run return 0
scoreboard players add #walk zb.t 1
execute unless score #walk zb.t matches 1..8 run scoreboard players set #walk zb.t 1
execute if score #walk zb.t matches 1 run return run function zyntra_beasts:step/1
execute if score #walk zb.t matches 2 run return run function zyntra_beasts:step/2
execute if score #walk zb.t matches 3 run return run function zyntra_beasts:step/3
execute if score #walk zb.t matches 4 run return run function zyntra_beasts:step/4
execute if score #walk zb.t matches 5 run return run function zyntra_beasts:step/5
execute if score #walk zb.t matches 6 run return run function zyntra_beasts:step/6
execute if score #walk zb.t matches 7 run return run function zyntra_beasts:step/7
execute if score #walk zb.t matches 8 run return run function zyntra_beasts:step/8
