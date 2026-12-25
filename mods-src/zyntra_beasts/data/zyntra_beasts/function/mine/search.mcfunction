execute if score #budget zb.t matches ..0 run return 0
scoreboard players remove #budget zb.t 1
scoreboard players operation #i zb.t = @s zb.si
scoreboard players operation #tier zb.t = @s zb.tier
scoreboard players operation #rare zb.t = @s zb.rare
scoreboard players set #found zb.t 0
execute on owner at @s align xyz run function zyntra_beasts:mine/scan
execute if score #found zb.t matches 1 run return run function zyntra_beasts:mine/start
scoreboard players add @s zb.si 1
execute if score @s zb.si >= @s zb.reach run function zyntra_beasts:mine/nothing
