tag @s add zb.dying
tag @s add zb.held
scoreboard players set @s zb.step 0
scoreboard players operation #den zb.t = @s zb.den
execute as @e[type=minecraft:marker,tag=zb.lair] if score @s zb.den = #den zb.t run function zyntra_beasts:lair/rest
function zyntra_beasts:boss/bars_off
scoreboard players set #f zb.t 13
function zyntra_beasts:body/still
playsound minecraft:entity.wither.death hostile @a[distance=..64] ~ ~ ~ 1 1.3
particle minecraft:explosion_emitter ~ ~2 ~
