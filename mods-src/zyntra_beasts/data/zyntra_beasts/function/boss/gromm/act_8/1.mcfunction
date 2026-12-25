data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:entity.ravager.roar hostile @a[distance=..40] ~ ~ ~ 2 0.5
particle minecraft:dust{color:[0.17,0.85,0.81],scale:1.7} ~ ~2.6 ~ 1.6 1.8 1.6 0 40
