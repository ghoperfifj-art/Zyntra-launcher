scoreboard players set @s zb.mode 3
scoreboard players set @s zb.quiet 0
scoreboard players set @s zb.wait 0
scoreboard players set @s zb.si 0
function zyntra_beasts:pet/obey
particle minecraft:happy_villager ~ ~1 ~ .4 .3 .4 0 6
execute on owner run title @s actionbar {translate:"zyntra_beasts.say.mine",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"white"}
