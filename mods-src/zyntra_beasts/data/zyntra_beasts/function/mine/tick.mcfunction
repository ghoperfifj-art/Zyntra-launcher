execute if score @s zb.job matches 0 if score @s zb.wait > #now zb.t run return 0
scoreboard players operation #id zb.t = @s zb.id
scoreboard players set #near zb.t 0
execute on owner if entity @s[distance=..34] run scoreboard players set #near zb.t 1
execute if score #near zb.t matches 0 run return run execute if entity @s[tag=zb.dig] run function zyntra_beasts:mine/stop
execute if score @s zb.job matches 0 run return run function zyntra_beasts:mine/search
execute on owner run tag @s add zb.own
execute if score @s zb.job matches 1 run function zyntra_beasts:mine/go
execute if score @s zb.job matches 2 run function zyntra_beasts:mine/dig
execute if score @s zb.job matches 3 run function zyntra_beasts:mine/home
tag @a[tag=zb.own] remove zb.own
