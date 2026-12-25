tag @e[tag=zb.hunter,distance=..48] remove zb.hunter
execute as @e[distance=..22,type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,tag=!zb.pet] if function zyntra_beasts:senses/hunts run tag @s add zb.hunter
tag @e[tag=zb.boss,tag=!zb.sleep,distance=..32] add zb.hunter
