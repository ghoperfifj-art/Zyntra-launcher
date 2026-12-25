scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 14
tag @s add zb.me
tag @e[tag=zb.this] remove zb.this
scoreboard players set #k zb.t 0
execute at @s anchored eyes positioned ^ ^ ^ run function zyntra_beasts:whistle/ray
execute if score #steps zb.t matches 60 unless entity @e[tag=zb.this,limit=1] at @s as @e[tag=zb.pet,distance=..64,sort=nearest] run function zyntra_beasts:whistle/near
function zyntra_beasts:whistle/open
tag @e[tag=zb.this] remove zb.this
tag @s remove zb.me
