scoreboard players set @s zb.pose 12
function zyntra_beasts:foe/hold
execute at @a[distance=..28,gamemode=!creative,gamemode=!spectator] run summon minecraft:marker ~ ~ ~ {Tags:["zb.mk_voltar"]}
playsound minecraft:block.trial_spawner.about_to_spawn_item hostile @a[distance=..40] ~ ~ ~ 1.6 1.2
