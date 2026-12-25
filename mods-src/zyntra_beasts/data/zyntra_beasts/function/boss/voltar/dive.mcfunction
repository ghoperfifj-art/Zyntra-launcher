execute if entity @a[distance=..2.8,gamemode=!creative,gamemode=!spectator,limit=1] run return run function zyntra_beasts:boss/voltar/ram
execute unless entity @a[distance=..44,gamemode=!creative,gamemode=!spectator,limit=1] run return run function zyntra_beasts:boss/voltar/land
execute facing entity @p[gamemode=!creative,gamemode=!spectator] feet run tp @s ^ ^ ^.85 ~ 0
particle minecraft:electric_spark ~ ~1.4 ~ .6 .6 .6 .2 6
