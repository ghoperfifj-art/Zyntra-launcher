execute if entity @s[tag=zb.cub] run function zyntra_beasts:body/grow
execute on target run scoreboard players set #some zb.t 1
execute on attacker run scoreboard players set #some zb.t 1
execute if entity @s[tag=zb.busy] run scoreboard players set #some zb.t 1
execute if entity @s[tag=zb.dig] run scoreboard players set #some zb.t 1
execute if score #some zb.t matches 1 run function zyntra_beasts:body/pose
