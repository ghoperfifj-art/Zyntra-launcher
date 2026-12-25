execute if block ~ ~ ~ #minecraft:ores run function zyntra_beasts:mine/ore_take
execute if entity @a[tag=zb.own,distance=..22] run function zyntra_beasts:mine/vein
execute if score #more zb.t matches 0 run kill @s
