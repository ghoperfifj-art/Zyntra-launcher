tag @n[tag=zb.fiend] add zb.now
execute positioned ~ ~-.9 ~ as @a[distance=..2.2,gamemode=!creative,gamemode=!spectator] run damage @s 5 minecraft:lightning_bolt by @n[tag=zb.now]
execute positioned ~ ~-.9 ~ as @e[tag=zb.pet,distance=..2.2] run damage @s 2.5 minecraft:lightning_bolt by @n[tag=zb.now]
particle minecraft:electric_spark ~ ~ ~ .6 .6 .6 .5 30
playsound minecraft:entity.lightning_bolt.impact hostile @a[distance=..24] ~ ~ ~ 0.5 1.7
tag @e[tag=zb.now] remove zb.now
kill @s
