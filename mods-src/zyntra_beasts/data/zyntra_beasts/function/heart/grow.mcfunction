scoreboard players add @s zb.pts 3
function zyntra_beasts:pet/obey
function zyntra_beasts:pet/heal
function zyntra_beasts:pet/name
particle minecraft:totem_of_undying ~ ~.9 ~ .6 .6 .6 .3 60
playsound minecraft:block.beacon.power_select neutral @a[distance=..24] ~ ~ ~ 1 1.4
execute on owner run tellraw @s {translate:"zyntra_beasts.say.heart",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"gold"}
