tag @n[tag=zb.fiend] add zb.now
execute positioned ~ ~-.9 ~ as @a[distance=..1.5,gamemode=!creative,gamemode=!spectator] run damage @s 4 minecraft:mob_projectile by @n[tag=zb.now]
execute positioned ~ ~-.9 ~ as @e[tag=zb.pet,distance=..1.5] run damage @s 2.0 minecraft:mob_projectile by @n[tag=zb.now]
execute as @a[distance=..2.2,gamemode=!creative,gamemode=!spectator] at @s run function zyntra_beasts:shot/ignite
particle minecraft:lava ~ ~ ~ .1 .1 .1 0 5
playsound minecraft:entity.generic.extinguish_fire hostile @a[distance=..16] ~ ~ ~ 0.5 1.4
tag @e[tag=zb.now] remove zb.now
kill @s
