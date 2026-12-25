execute at @s run playsound minecraft:block.note_block.flute player @a[distance=..20] ~ ~ ~ .8 1.8
execute unless entity @e[tag=zb.this,limit=1] if score #steps zb.t matches 60 run return run title @s actionbar {translate:"zyntra_beasts.say.nobody",color:"gray"}
execute unless entity @e[tag=zb.this,limit=1] run return 0
scoreboard players set #ok zb.t 0
execute as @e[tag=zb.this,limit=1] if function zyntra_beasts:pet/is_mine run scoreboard players set #ok zb.t 1
execute if score #ok zb.t matches 0 run return run title @s actionbar {translate:"zyntra_beasts.say.alien",color:"red"}
execute as @e[tag=zb.this,limit=1] at @s run function zyntra_beasts:pet/obey
function zyntra_beasts:window/open
