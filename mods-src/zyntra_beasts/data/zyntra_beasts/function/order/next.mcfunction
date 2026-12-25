scoreboard players set #best zb.t 2147483647
scoreboard players set #first zb.t 2147483647
execute as @e[tag=zb.pet] if function zyntra_beasts:pet/is_mine run function zyntra_beasts:order/next_one
execute if score #best zb.t matches 2147483647 run scoreboard players operation #best zb.t = #first zb.t
execute if score #best zb.t = #sel zb.t run return run title @s actionbar {translate:"zyntra_beasts.say.alone",color:"gray"}
tag @e[tag=zb.this] remove zb.this
execute as @e[tag=zb.pet] if score @s zb.id = #best zb.t run tag @s add zb.this
function zyntra_beasts:window/open
