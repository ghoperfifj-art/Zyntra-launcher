scoreboard players operation @s zb.sel = @e[tag=zb.this,limit=1] zb.id
execute as @e[tag=zb.this,limit=1] run function zyntra_beasts:window/read
scoreboard players enable @s zb.order
function zyntra_beasts:quiet/on
function zyntra_beasts:window/main with storage zyntra_beasts:w
