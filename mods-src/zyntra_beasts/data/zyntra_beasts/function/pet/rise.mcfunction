tag @s remove zb.fainted
data modify entity @s Invulnerable set value 0b
function zyntra_beasts:pet/obey
function zyntra_beasts:pet/name
execute on owner run title @s actionbar {translate:"zyntra_beasts.say.rise",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"green"}
