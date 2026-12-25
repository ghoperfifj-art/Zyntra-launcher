data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:entity.creaking.activate hostile @a[distance=..40] ~ ~ ~ 2 0.5
particle minecraft:dust{color:[0.45,0.9,0.16],scale:1.7} ~ ~2.6 ~ 1.8 1.8 1.8 0 50
