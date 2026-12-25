execute store result storage zyntra_beasts:t k int 1 run scoreboard players get @s zb.kind
function zyntra_beasts:pet/name_m with storage zyntra_beasts:t
execute if data entity @s CustomName{} run return run data modify storage zyntra_beasts:w name set from entity @s CustomName
execute if data entity @s CustomName run data modify storage zyntra_beasts:w name set value {text:""}
execute if data entity @s CustomName run data modify storage zyntra_beasts:w name.text set from entity @s CustomName
