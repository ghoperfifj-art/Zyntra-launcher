scoreboard players add #k zb.t 1
execute positioned ~-.5 ~-.5 ~-.5 run tag @e[tag=zb.pet,dx=0,dy=0,dz=0,sort=nearest,limit=1] add zb.this
execute if entity @e[tag=zb.this,limit=1] run return 1
execute if score #k zb.t < #steps zb.t positioned ^ ^ ^.5 run function zyntra_beasts:whistle/ray
