scoreboard players add @s zb.rare 1
execute if score @s zb.rare matches 2.. run scoreboard players set @s zb.rare 0
scoreboard players set @s zb.si 0
execute if score @s zb.rare matches 0 on owner run title @s actionbar {translate:"zyntra_beasts.say.any",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"white"}
execute if score @s zb.rare matches 1 on owner run title @s actionbar {translate:"zyntra_beasts.say.rare",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"white"}
