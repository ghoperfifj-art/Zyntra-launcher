# fire on the ground would eat houses and woods, so a small ball of fire falls on the head instead
execute store result score #b zb.t run data get entity @s Fire
execute if score #b zb.t matches 1.. run return 0
execute if block ~ ~2.6 ~ #minecraft:air run summon minecraft:small_fireball ~ ~2.6 ~ {Motion:[0.0d,-0.9d,0.0d]}
