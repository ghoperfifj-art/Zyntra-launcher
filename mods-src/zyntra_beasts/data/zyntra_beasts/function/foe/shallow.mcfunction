execute if entity @s[tag=zb.warder] run return fail
execute if entity @a[distance=..20,limit=1] run return fail
execute unless predicate {type:"minecraft:location_check",predicate:{dimension:"minecraft:overworld"}} run return fail
execute positioned over world_surface if entity @s[distance=..9] run return 1
return fail
