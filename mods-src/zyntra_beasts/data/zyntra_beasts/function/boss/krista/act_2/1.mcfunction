data modify entity @s NoAI set value 1b
scoreboard players set @s zb.pose 9
function zyntra_beasts:foe/hold
playsound minecraft:entity.illusioner.cast_spell hostile @a[distance=..40] ~ ~ ~ 1.6 0.8
execute at @a[distance=..28,gamemode=!creative,gamemode=!spectator] run summon minecraft:marker ~ ~ ~ {Tags:["zb.mk_krista"]}
