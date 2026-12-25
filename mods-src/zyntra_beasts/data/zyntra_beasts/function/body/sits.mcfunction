execute store result score #sit zb.t run data get entity @s Sitting
execute if score #sit zb.t matches 1 if entity @s[tag=!zb.sits] run function zyntra_beasts:body/pose
execute if score #sit zb.t matches 0 if entity @s[tag=zb.sits] run function zyntra_beasts:body/pose
