tag @s add zb.pet
execute unless score @s zb.id matches 1.. run function zyntra_beasts:new_id
execute if entity @s[type=minecraft:wolf] run scoreboard players set @s zb.kind 6
execute if entity @s[type=minecraft:cat] run scoreboard players set @s zb.kind 7
execute if entity @s[type=minecraft:parrot] run scoreboard players set @s zb.kind 8
execute unless score @s zb.lvl matches 1.. run scoreboard players set @s zb.lvl 1
scoreboard players set @s zb.xp 0
scoreboard players set @s zb.str 0
scoreboard players set @s zb.vit 0
scoreboard players set @s zb.dig 0
scoreboard players set @s zb.mode 0
scoreboard players set @s zb.rare 0
scoreboard players set @s zb.cd 0
scoreboard players set @s zb.hunt 0
scoreboard players set @s zb.prey 0
scoreboard players set @s zb.faint 0
scoreboard players set @s zb.gcd 0
scoreboard players set @s zb.job 0
scoreboard players set @s zb.si 0
scoreboard players set @s zb.wait 0
scoreboard players set @s zb.quiet 0
scoreboard players set @s zb.stage 0
scoreboard players set @s zb.pts 1
execute store result score #sit zb.t run data get entity @s Sitting
execute if score @s zb.kind matches 6.. if score #sit zb.t matches 1 run scoreboard players set @s zb.mode 1
function zyntra_beasts:pet/need
function zyntra_beasts:pet/apply
function zyntra_beasts:pet/heal
function zyntra_beasts:pet/obey
function zyntra_beasts:pet/name
particle minecraft:heart ~ ~1 ~ .5 .4 .5 0 8
playsound minecraft:entity.player.levelup neutral @a[distance=..16] ~ ~ ~ .6 1.6
execute on owner run function zyntra_beasts:pet/welcome
