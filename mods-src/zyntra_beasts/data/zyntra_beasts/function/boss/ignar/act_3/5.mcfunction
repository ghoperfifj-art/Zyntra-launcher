execute as @a[distance=..3.4,gamemode=!creative,gamemode=!spectator] run damage @s 10 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=..3.4] run damage @s 5.0 minecraft:mob_attack by @n[tag=zb.now]
particle minecraft:flame ~ ~1.4 ~ 1 1 1 .08 40
