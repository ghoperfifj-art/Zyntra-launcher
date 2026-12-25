execute unless entity @s[tag=zb.whistle] run give @s zyntra_beasts:whistle
tag @s add zb.whistle
tellraw @s {translate:"zyntra_beasts.say.tamed",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}]}
