# throws it at the player: the way there, a block long, is measured with a marker
execute facing entity @p[distance=..40,gamemode=!creative,gamemode=!spectator] feet rotated ~ 0 positioned ^ ^ ^1 summon minecraft:marker run function zyntra_beasts:foe/leap_way
execute store result score #x0 zb.t run data get entity @s Pos[0] 1000
execute store result score #z0 zb.t run data get entity @s Pos[2] 1000
scoreboard players operation #x1 zb.t -= #x0 zb.t
scoreboard players operation #z1 zb.t -= #z0 zb.t
scoreboard players operation #x1 zb.t *= #along zb.t
scoreboard players operation #z1 zb.t *= #along zb.t
execute store result storage zyntra_beasts:t vx double 0.000001 run scoreboard players get #x1 zb.t
execute store result storage zyntra_beasts:t vz double 0.000001 run scoreboard players get #z1 zb.t
function zyntra_beasts:foe/leap_m with storage zyntra_beasts:t
