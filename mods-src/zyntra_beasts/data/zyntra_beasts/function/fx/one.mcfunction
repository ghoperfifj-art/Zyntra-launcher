scoreboard players remove @s zb.wait 1
execute if score @s zb.wait matches ..0 run return run kill @s
execute unless entity @s[tag=zb.up] run return run function zyntra_beasts:fx/up
execute if score @s zb.wait matches 2 run function zyntra_beasts:fx/down
