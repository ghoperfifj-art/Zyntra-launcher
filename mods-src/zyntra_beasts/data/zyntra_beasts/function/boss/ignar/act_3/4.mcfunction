scoreboard players set @s zb.pose 11
function zyntra_beasts:foe/hold
data modify entity @s NoAI set value 0b
scoreboard players set #along zb.t 1350
data modify storage zyntra_beasts:t vy set value 0.34
function zyntra_beasts:foe/leap
playsound minecraft:item.trident.riptide_2 hostile @a[distance=..40] ~ ~ ~ 1.4 0.6
