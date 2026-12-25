# half of its health gone: it rages from now on
execute if entity @s[tag=zb.heal] run function zyntra_beasts:boss/healing
execute store result score #h zb.t run data get entity @s Health
execute store result score #m zb.t run attribute @s minecraft:max_health get
scoreboard players operation #h zb.t *= #2 zb.t
execute if score @s zb.phase matches 1 if score @s zb.job matches ..0 if score #h zb.t < #m zb.t run function zyntra_beasts:boss/rage
# it does not leave its hall, and lies down again when nobody is there any more
execute if entity @s[tag=zb.homed] unless entity @e[type=minecraft:marker,tag=zb.lair,distance=..34] run function zyntra_beasts:boss/home
execute if entity @a[distance=..44,gamemode=!spectator,limit=1] run return run scoreboard players set @s zb.quiet 0
scoreboard players add @s zb.quiet 1
execute if score @s zb.quiet matches 60.. if entity @s[tag=zb.homed] run function zyntra_beasts:boss/retire
