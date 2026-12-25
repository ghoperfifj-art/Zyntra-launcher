scoreboard players operation #add zb.t = @s zb.hunt
scoreboard players operation #add zb.t /= #4 zb.t
scoreboard players add #add zb.t 4
execute if score #add zb.t matches 60.. run scoreboard players set #add zb.t 60
function zyntra_beasts:pet/gain
function zyntra_beasts:pet/tell
