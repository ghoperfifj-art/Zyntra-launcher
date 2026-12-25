scoreboard players operation @s zb.xp += #add zb.t
execute if score @s zb.lvl matches 20.. if score @s zb.xp > @s zb.need run scoreboard players operation @s zb.xp = @s zb.need
execute if score @s zb.lvl matches ..19 if score @s zb.xp >= @s zb.need run function zyntra_beasts:pet/level_up
