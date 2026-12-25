data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
playsound minecraft:block.beacon.activate hostile @a[distance=..40] ~ ~ ~ 1.4 0.7
