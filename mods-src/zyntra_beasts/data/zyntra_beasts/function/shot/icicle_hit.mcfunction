tag @n[tag=zb.fiend] add zb.now
execute positioned ~ ~-.9 ~ as @a[distance=..1.5,gamemode=!creative,gamemode=!spectator] run damage @s 5 minecraft:mob_projectile by @n[tag=zb.now]
execute positioned ~ ~-.9 ~ as @e[tag=zb.pet,distance=..1.5] run damage @s 2.5 minecraft:mob_projectile by @n[tag=zb.now]
execute positioned ~ ~-.9 ~ as @a[distance=..1.8,gamemode=!creative,gamemode=!spectator] run effect give @s minecraft:slowness 2 1
particle minecraft:block{block_state:"minecraft:blue_ice"} ~ ~ ~ .2 .2 .2 0 16
playsound minecraft:block.glass.break hostile @a[distance=..16] ~ ~ ~ 0.8 1.4
tag @e[tag=zb.now] remove zb.now
kill @s
