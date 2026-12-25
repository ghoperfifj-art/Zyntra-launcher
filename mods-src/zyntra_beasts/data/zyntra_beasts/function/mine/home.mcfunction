tp @s ~ ~ ~ facing entity @a[tag=zb.own,limit=1] feet
execute at @s run tp @s ^ ^ ^.55
execute at @s unless block ~ ~ ~ #minecraft:replaceable run function zyntra_beasts:mine/dust
execute at @s if entity @a[tag=zb.own,distance=..2.4] run function zyntra_beasts:mine/stop
