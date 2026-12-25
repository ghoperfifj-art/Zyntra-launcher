scoreboard players operation @s zb.gcd = #now zb.t
scoreboard players add @s zb.gcd 15
data modify entity @s Silent set value 1b
damage @s 0.01 minecraft:mob_attack by @n[tag=zb.foe]
data merge entity @s {Silent:0b,HurtTime:0s}
