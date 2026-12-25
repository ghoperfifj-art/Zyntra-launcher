scoreboard players add #now zb.t 1
execute as @a[scores={zb.order=1..}] at @s run function zyntra_beasts:order/run
execute as @e[type=zyntra_beasts:stonemaw] at @s run function zyntra_beasts:body/tick_1
execute as @e[type=zyntra_beasts:firemane] at @s run function zyntra_beasts:body/tick_2
execute as @e[type=zyntra_beasts:frostfang] at @s run function zyntra_beasts:body/tick_3
execute as @e[type=zyntra_beasts:woodward] at @s run function zyntra_beasts:body/tick_4
execute as @e[type=zyntra_beasts:stormwing] at @s run function zyntra_beasts:body/tick_5
execute if entity @e[tag=zb.miner,limit=1] run function zyntra_beasts:mine/all
function zyntra_beasts:foe/newcomers
execute if entity @e[tag=zb.fiend,limit=1] run function zyntra_beasts:foe/ticks
execute if entity @e[tag=zb.boss,limit=1] run function zyntra_beasts:boss/ticks
execute as @e[type=minecraft:item_display,tag=zb.shot] at @s run function zyntra_beasts:shot/fly
function zyntra_beasts:fx/all
