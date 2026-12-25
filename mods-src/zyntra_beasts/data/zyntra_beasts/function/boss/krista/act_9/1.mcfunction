data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:entity.illusioner.prepare_blindness hostile @a[distance=..40] ~ ~ ~ 2 0.8
particle minecraft:snowflake ~ ~2 ~ 1.4 1.8 1.4 .08 70
