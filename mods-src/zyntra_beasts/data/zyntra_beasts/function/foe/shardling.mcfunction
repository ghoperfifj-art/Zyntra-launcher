execute unless entity @a[distance=2.6..9,gamemode=!creative,gamemode=!spectator,limit=1] run return 0
execute unless entity @s[nbt={OnGround:1b}] run return 0
scoreboard players operation @s zb.cd = #now zb.t
scoreboard players add @s zb.cd 50
scoreboard players set #along zb.t 850
data modify storage zyntra_beasts:t vy set value 0.42
function zyntra_beasts:foe/leap
playsound minecraft:block.amethyst_block.resonate hostile @a[distance=..16] ~ ~ ~ 1 1.6
particle minecraft:dust{color:[0.68,0.3,0.95],scale:1.2} ~ ~.4 ~ .3 .2 .3 0 10
