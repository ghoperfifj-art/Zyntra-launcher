function zyntra_beasts:quiet/off
scoreboard players operation #o zb.t = @s zb.order
scoreboard players set @s zb.order 0
execute if score #o zb.t matches 10 run return 0
scoreboard players operation #sel zb.t = @s zb.sel
tag @s add zb.me
tag @e[tag=zb.this] remove zb.this
execute as @e[tag=zb.pet] if score @s zb.id = #sel zb.t if function zyntra_beasts:pet/is_mine run tag @s add zb.this
execute unless entity @e[tag=zb.this,limit=1] run title @s actionbar {translate:"zyntra_beasts.say.far",color:"red"}
execute as @e[tag=zb.this,limit=1] at @s run function zyntra_beasts:order/pet
execute if entity @e[tag=zb.this,limit=1] run function zyntra_beasts:order/player
tag @e[tag=zb.this] remove zb.this
tag @s remove zb.me
