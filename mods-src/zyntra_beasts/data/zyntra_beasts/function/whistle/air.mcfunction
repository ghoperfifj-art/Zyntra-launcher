advancement revoke @s only zyntra_beasts:whistle_air
execute if score @s zb.cd > #now zb.t run return 0
scoreboard players set #steps zb.t 60
function zyntra_beasts:whistle/use
