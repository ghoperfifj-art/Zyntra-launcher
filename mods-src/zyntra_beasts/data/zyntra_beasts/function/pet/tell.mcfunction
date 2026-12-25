function zyntra_beasts:pet/name
scoreboard players operation #x zb.t = @s zb.xp
scoreboard players operation #n zb.t = @s zb.need
execute on owner run title @s actionbar {translate:"zyntra_beasts.say.dug",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true},{score:{name:"#add",objective:"zb.t"}},{score:{name:"#x",objective:"zb.t"}},{score:{name:"#n",objective:"zb.t"}}],color:"aqua"}
