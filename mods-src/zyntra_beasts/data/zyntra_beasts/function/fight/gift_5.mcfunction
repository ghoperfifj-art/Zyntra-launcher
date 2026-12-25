function zyntra_beasts:fight/around
execute as @e[tag=zb.foe,distance=..8,sort=nearest,limit=4] at @s run function zyntra_beasts:fight/spark with storage zyntra_beasts:t
tag @e[tag=zb.foe] remove zb.foe
playsound minecraft:entity.lightning_bolt.impact neutral @a[distance=..16] ~ ~ ~ .5 1.7
