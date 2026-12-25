summon zyntra_beasts:ignar ~ ~ ~ {Tags:["zb.sleep","zb.homed","zb.fresh"],PersistenceRequired:1b,NoAI:1b,Invulnerable:1b,Silent:1b}
execute rotated as @s run tp @e[tag=zb.fresh] ~ ~ ~ ~ 0
scoreboard players operation @e[tag=zb.fresh] zb.den = #den zb.t
execute as @e[tag=zb.fresh] at @s run function zyntra_beasts:body/dress
execute as @e[tag=zb.fresh] at @s run function zyntra_beasts:boss/lie
tag @e[tag=zb.fresh] remove zb.fresh
summon zyntra_beasts:cinderling ~7 ~.5 ~5 {Tags:["zb.warder"],PersistenceRequired:1b}
summon zyntra_beasts:cinderling ~-7 ~.5 ~5 {Tags:["zb.warder"],PersistenceRequired:1b}
summon zyntra_beasts:cinderling ~0 ~.5 ~-8 {Tags:["zb.warder"],PersistenceRequired:1b}
summon zyntra_beasts:cinderling ~6 ~.5 ~-6 {Tags:["zb.warder"],PersistenceRequired:1b}
