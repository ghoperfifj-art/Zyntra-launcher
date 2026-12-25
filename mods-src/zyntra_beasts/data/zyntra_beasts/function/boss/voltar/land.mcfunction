# spent, it lies on the ground for four seconds: the time to strike
tag @s remove zb.dive
tag @s add zb.down
scoreboard players set @s zb.step 11
scoreboard players set @s zb.pose 13
function zyntra_beasts:foe/hold
playsound minecraft:entity.phantom.hurt hostile @a[distance=..40] ~ ~ ~ 1.4 0.7
