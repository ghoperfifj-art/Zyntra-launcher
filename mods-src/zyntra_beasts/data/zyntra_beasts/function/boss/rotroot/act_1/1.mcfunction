data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
execute at @a[distance=..28,gamemode=!creative,gamemode=!spectator] run summon minecraft:marker ~ ~ ~ {Tags:["zb.mk_rotroot"]}
playsound minecraft:block.roots.break hostile @a[distance=..40] ~ ~ ~ 1.4 0.5
