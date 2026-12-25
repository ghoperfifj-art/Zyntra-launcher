data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
playsound minecraft:entity.illusioner.mirror_move hostile @a[distance=..40] ~ ~ ~ 1.6 1
particle minecraft:snowflake ~ ~2 ~ .8 1.6 .8 .1 90
