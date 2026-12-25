# a statue among the stones of its hall, until somebody comes too near
tag @s add zb.sleep
tag @s remove zb.down
tag @s remove zb.dive
scoreboard players set @s zb.job 0
data merge entity @s {NoAI:1b,Invulnerable:1b,Silent:1b}
scoreboard players set @s zb.pose 13
function zyntra_beasts:foe/hold
attribute @s minecraft:movement_speed modifier remove zyntra_beasts:rage
scoreboard players operation #id zb.t = @s zb.id
scoreboard players set #tint zb.t 7368816
execute if entity @s[type=zyntra_beasts:rotroot] run scoreboard players set #tint zb.t 12106936
execute as @e[type=minecraft:item_display,tag=zb.body,distance=..9] if score @s zb.id = #id zb.t run function zyntra_beasts:boss/grey
function zyntra_beasts:boss/unbar
