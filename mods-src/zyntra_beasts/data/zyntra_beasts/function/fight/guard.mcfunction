execute if score @s zb.gcd > #now zb.t run return 0
execute on target run return 0
execute on owner at @s run tag @e[tag=zb.hunter,distance=..18,type=!minecraft:creeper] add zb.foe
execute if entity @e[tag=zb.foe,distance=..26,limit=1] run function zyntra_beasts:fight/attack
tag @e[tag=zb.foe] remove zb.foe
