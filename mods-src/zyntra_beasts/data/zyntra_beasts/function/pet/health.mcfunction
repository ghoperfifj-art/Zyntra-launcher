execute store result score #h zb.t run data get entity @s Health 10
execute unless score #h zb.t < @s zb.low run return fail
execute if entity @s[tag=zb.heal] run return fail
function zyntra_beasts:pet/faint
return 1
