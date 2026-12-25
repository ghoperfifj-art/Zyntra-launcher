execute if entity @s[tag=zb.sleep] run return run function zyntra_beasts:boss/asleep
function zyntra_beasts:boss/watch
execute if score @s zb.job matches 1.. run return run function zyntra_beasts:boss/act
execute if score @s zb.cd > #now zb.t run return 0
execute unless entity @a[distance=..30,gamemode=!creative,gamemode=!spectator,limit=1] run return 0
function zyntra_beasts:boss/choose
