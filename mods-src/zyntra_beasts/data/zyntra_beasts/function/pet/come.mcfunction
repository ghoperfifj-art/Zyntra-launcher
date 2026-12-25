execute if entity @s[tag=zb.dig] run function zyntra_beasts:mine/stop
tp @s @a[tag=zb.me,limit=1]
execute at @s run particle minecraft:poof ~ ~.5 ~ .3 .3 .3 .02 12
execute at @s run playsound minecraft:entity.fox.teleport neutral @a[distance=..16] ~ ~ ~ .7 1.3
