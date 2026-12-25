scoreboard players set @s zb.step 0
# in a rage it calls its own, every half a minute, while there are few of them
execute store result score #g zb.t if entity @e[tag=zb.warder,distance=..44]
execute if score @s zb.phase matches 2 if score @s zb.wait <= #now zb.t if score #g zb.t matches ..4 run return run scoreboard players set @s zb.job 4
execute store result score #a zb.t run random value 1..2
scoreboard players operation @s zb.si += #a zb.t
execute if score @s zb.si matches 4.. run scoreboard players remove @s zb.si 3
scoreboard players operation @s zb.job = @s zb.si
