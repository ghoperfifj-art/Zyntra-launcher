data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 640
playsound minecraft:entity.illusioner.prepare_blindness hostile @a[distance=..40] ~ ~ ~ 2 0.8
particle minecraft:snowflake ~ ~2 ~ 1.4 1.8 1.4 .08 70
