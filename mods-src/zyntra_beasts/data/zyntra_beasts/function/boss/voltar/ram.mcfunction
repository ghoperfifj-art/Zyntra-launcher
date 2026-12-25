tag @s add zb.now
execute as @a[distance=..3.4,gamemode=!creative,gamemode=!spectator] run damage @s 10 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=..3.4] run damage @s 5.0 minecraft:mob_attack by @n[tag=zb.now]
execute as @a[distance=..3.4,gamemode=!creative,gamemode=!spectator] run effect give @s minecraft:levitation 1 6 true
tag @s remove zb.now
particle minecraft:explosion ~ ~1 ~ 1 .4 1 0 4
playsound minecraft:entity.generic.explode hostile @a[distance=..40] ~ ~ ~ 1.2 1.3
function zyntra_beasts:boss/voltar/land
