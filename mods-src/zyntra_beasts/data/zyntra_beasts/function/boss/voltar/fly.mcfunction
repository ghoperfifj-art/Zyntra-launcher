execute if entity @s[tag=zb.down] run return run execute if block ~ ~-.3 ~ #minecraft:air run tp @s ~ ~-.3 ~
execute if entity @s[tag=zb.dive] run return run function zyntra_beasts:boss/voltar/dive
execute unless entity @a[distance=..44,gamemode=!creative,gamemode=!spectator,limit=1] run return run function zyntra_beasts:boss/voltar/round
execute if entity @a[distance=..10,gamemode=!creative,gamemode=!spectator,limit=1] facing entity @p[gamemode=!creative,gamemode=!spectator] feet rotated ~118 0 run tp @s ^ ^ ^.4 ~ ~
execute if entity @a[distance=10.01..15,gamemode=!creative,gamemode=!spectator,limit=1] unless entity @a[distance=..10,gamemode=!creative,gamemode=!spectator,limit=1] facing entity @p[gamemode=!creative,gamemode=!spectator] feet rotated ~80 0 run tp @s ^ ^ ^.42 ~ ~
execute unless entity @a[distance=..15,gamemode=!creative,gamemode=!spectator,limit=1] facing entity @p[gamemode=!creative,gamemode=!spectator] feet rotated ~18 0 run tp @s ^ ^ ^.46 ~ ~
execute at @s run function zyntra_beasts:boss/voltar/height
