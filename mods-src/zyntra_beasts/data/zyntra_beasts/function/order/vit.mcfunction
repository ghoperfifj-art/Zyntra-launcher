execute unless score @s zb.pts matches 1.. run return 0
execute if score @s zb.vit matches 10.. run return 0
scoreboard players remove @s zb.pts 1
scoreboard players add @s zb.vit 1
function zyntra_beasts:pet/apply
function zyntra_beasts:pet/heal
particle minecraft:enchant ~ ~1.4 ~ .4 .4 .4 .5 30
playsound minecraft:block.enchantment_table.use neutral @a[distance=..16] ~ ~ ~ .8 1.4
