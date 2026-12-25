execute if entity @s[tag=zb.heal] run function zyntra_beasts:pet/healing
execute if entity @s[tag=zb.fainted] run return run function zyntra_beasts:pet/fainted
execute if entity @s[tag=zb.dig] run return 0
execute on target run scoreboard players set #some zb.t 1
execute if entity @s[tag=zb.hunting] run scoreboard players set #some zb.t 1
execute if score #some zb.t matches 1 run function zyntra_beasts:fight/look
