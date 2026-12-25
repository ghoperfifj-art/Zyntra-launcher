tag @s add zb.fainted
scoreboard players operation @s zb.faint = #now zb.t
scoreboard players add @s zb.faint 300
scoreboard players set @s zb.hunt 0
scoreboard players set @s zb.prey 0
tag @s remove zb.hunting
data merge entity @s {Invulnerable:1b,Sitting:1b,Fire:0s}
effect give @s minecraft:regeneration 15 2 true
function zyntra_beasts:pet/name
particle minecraft:smoke ~ ~.6 ~ .4 .3 .4 .02 20
playsound minecraft:entity.wolf.whine neutral @a[distance=..24] ~ ~ ~ 1 .8
execute on owner run tellraw @s {translate:"zyntra_beasts.say.faint",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"red"}
