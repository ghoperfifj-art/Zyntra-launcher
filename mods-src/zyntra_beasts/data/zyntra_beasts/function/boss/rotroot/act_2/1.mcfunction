data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
playsound minecraft:block.fungus.break hostile @a[distance=..40] ~ ~ ~ 2 0.4
particle minecraft:dust{color:[0.45,0.9,0.16],scale:1.7} ~ ~2 ~ 2 1.4 2 0 60
