scoreboard players set @s zb.si 0
scoreboard players set @s zb.quiet 0
scoreboard players set @s zb.job 1
execute if entity @s[tag=zb.dig] run return 0
tag @s add zb.dig
data merge entity @s {NoAI:1b,Invulnerable:1b,Sitting:0b}
