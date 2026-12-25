scoreboard players set @s zb.pose 11
function zyntra_beasts:foe/hold
playsound minecraft:entity.generic.explode hostile @a[distance=..40] ~ ~ ~ 1.3 0.6
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~ ~.2 ~ 1.6 .1 1.6 .1 60
