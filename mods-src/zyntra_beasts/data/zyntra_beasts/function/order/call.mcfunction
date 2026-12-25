execute if score @s zb.mode matches 1 run scoreboard players set @s zb.mode 0
function zyntra_beasts:pet/come
function zyntra_beasts:pet/obey
execute on owner run title @s actionbar {translate:"zyntra_beasts.say.come",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"white"}
