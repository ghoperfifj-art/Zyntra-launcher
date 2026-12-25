particle minecraft:block{block_state:"minecraft:stone"} ~ ~.4 ~ .3 .3 .3 0 5
scoreboard players operation #p zb.t = #now zb.t
scoreboard players operation #p zb.t %= #5 zb.t
execute if score #p zb.t matches 0 run playsound minecraft:block.gravel.break block @a[distance=..14] ~ ~ ~ .5 .7
