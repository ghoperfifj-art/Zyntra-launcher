scoreboard players operation #p zb.t = #now zb.t
scoreboard players operation #p zb.t %= #4 zb.t
execute if score #p zb.t matches 0 run playsound minecraft:block.stone.hit block @a[distance=..14] ~ ~ ~ .8 .8
execute if score #p zb.t matches 0 run particle minecraft:block{block_state:"minecraft:stone"} ~ ~.5 ~ .4 .4 .4 0 6
execute if score @s zb.wait <= #now zb.t run function zyntra_beasts:mine/take
