scoreboard players set @s zb.si 0
execute if entity @s[tag=zb.dig] run return run scoreboard players set @s zb.job 3
scoreboard players operation @s zb.wait = #now zb.t
scoreboard players add @s zb.wait 60
execute if score @s zb.quiet matches 1 run return 0
scoreboard players set @s zb.quiet 1
function zyntra_beasts:pet/name
execute on owner run title @s actionbar {translate:"zyntra_beasts.say.none",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"gray"}
