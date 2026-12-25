$tag @s remove zb.k$(k)_$(s)
$execute as @e[type=minecraft:item_display,tag=zb.body,tag=zb.b$(k)_$(s)] if score @s zb.id = #id zb.t run tag @s remove zb.b$(k)_$(s)
