tag @n[tag=zb.fiend] add zb.now
execute positioned ~ ~-.6 ~ as @a[distance=..3,gamemode=!creative,gamemode=!spectator] run damage @s 8 minecraft:fireball by @n[tag=zb.now]
execute positioned ~ ~-.6 ~ as @e[tag=zb.pet,distance=..3] run damage @s 4.0 minecraft:fireball by @n[tag=zb.now]
execute as @a[distance=..3,gamemode=!creative,gamemode=!spectator] at @s run function zyntra_beasts:shot/ignite
particle minecraft:explosion ~ ~.4 ~ .8 .3 .8 0 5
particle minecraft:lava ~ ~.2 ~ .8 .2 .8 0 14
playsound minecraft:entity.generic.explode hostile @a[distance=..32] ~ ~ ~ 1.1 1.2
tag @e[tag=zb.now] remove zb.now
kill @s
