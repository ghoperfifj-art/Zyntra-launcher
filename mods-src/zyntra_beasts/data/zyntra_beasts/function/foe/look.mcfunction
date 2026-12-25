execute unless entity @a[distance=..48,limit=1] run return 0
scoreboard players set #hurt zb.t 0
execute store result score #h zb.t run data get entity @s HurtTime
execute if score #h zb.t matches 1.. run scoreboard players set #hurt zb.t 1
scoreboard players operation #f zb.t = @s zb.pose
execute if score #f zb.t matches 0 if entity @s[tag=!zb.boss] if entity @a[distance=..2.7,gamemode=!creative,gamemode=!spectator,limit=1] run function zyntra_beasts:foe/blow
execute if score #f zb.t matches 0 if entity @s[tag=zb.boss] if entity @a[distance=..4.6,gamemode=!creative,gamemode=!spectator,limit=1] run function zyntra_beasts:foe/blow
function zyntra_beasts:foe/show
