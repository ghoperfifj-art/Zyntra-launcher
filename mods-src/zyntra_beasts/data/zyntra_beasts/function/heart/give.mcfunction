advancement revoke @s only zyntra_beasts:heart
execute if score @s zb.cd > #now zb.t run return 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 10
tag @s add zb.me
tag @e[tag=zb.this] remove zb.this
scoreboard players set #steps zb.t 13
scoreboard players set #k zb.t 0
execute at @s anchored eyes positioned ^ ^ ^ run function zyntra_beasts:whistle/ray
scoreboard players set #ok zb.t 0
execute as @e[tag=zb.this,limit=1] if function zyntra_beasts:pet/is_mine run scoreboard players set #ok zb.t 1
execute if score #ok zb.t matches 1 run function zyntra_beasts:heart/take
tag @e[tag=zb.this] remove zb.this
tag @s remove zb.me
