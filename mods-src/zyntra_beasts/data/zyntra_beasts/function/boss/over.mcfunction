scoreboard players set @s zb.job 0
scoreboard players set @s zb.step 0
scoreboard players set @s zb.pose 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 60
execute if score @s zb.phase matches 2 run scoreboard players remove @s zb.cd 25
execute if entity @s[tag=!zb.flies] run data modify entity @s NoAI set value 0b
function zyntra_beasts:foe/hold
