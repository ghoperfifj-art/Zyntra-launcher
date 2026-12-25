scoreboard players set @s zb.phase 2
scoreboard players set @s zb.job 8
scoreboard players set @s zb.step 0
scoreboard players operation @s zb.wait = #now zb.t
attribute @s minecraft:movement_speed modifier add zyntra_beasts:rage 0.2 add_multiplied_base
particle minecraft:explosion_emitter ~ ~2.4 ~
playsound minecraft:entity.warden.sonic_boom hostile @a[distance=..40] ~ ~ ~ 1.4 0.6
