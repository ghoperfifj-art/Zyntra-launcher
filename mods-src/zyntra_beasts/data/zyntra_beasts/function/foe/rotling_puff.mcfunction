scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 130
summon minecraft:area_effect_cloud ~ ~.1 ~ {Radius:2.6f,Duration:70,WaitTime:4,RadiusPerTick:-0.012f,potion_contents:{potion:"minecraft:poison"}}
particle minecraft:dust{color:[0.45,0.9,0.16],scale:1.7} ~ ~1 ~ 1.4 .6 1.4 0 50
playsound minecraft:entity.puffer_fish.blow_out hostile @a[distance=..20] ~ ~ ~ 1.2 0.7
function zyntra_beasts:foe/done
