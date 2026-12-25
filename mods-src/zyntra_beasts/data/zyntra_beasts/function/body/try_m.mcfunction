$execute if entity @e[tag=zb.k$(k)_$(s),distance=..24,limit=1] run return run function zyntra_beasts:body/try
$tag @s add zb.k$(k)_$(s)
$execute as @e[type=minecraft:item_display,tag=zb.body] if score @s zb.id = #id zb.t run tag @s add zb.b$(k)_$(s)
