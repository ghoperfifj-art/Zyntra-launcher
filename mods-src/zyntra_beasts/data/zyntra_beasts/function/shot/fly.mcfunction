scoreboard players remove @s zb.wait 1
execute if score @s zb.wait matches ..0 run return run kill @s
execute if entity @s[tag=zb.s_ember] run return run function zyntra_beasts:shot/ember_fly
execute if entity @s[tag=zb.s_icicle] run return run function zyntra_beasts:shot/icicle_fly
execute if entity @s[tag=zb.s_spark] run return run function zyntra_beasts:shot/spark_fly
execute if entity @s[tag=zb.s_meteor] run return run function zyntra_beasts:shot/meteor_fly
