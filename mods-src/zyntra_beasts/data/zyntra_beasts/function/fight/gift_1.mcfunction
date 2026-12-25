function zyntra_beasts:fight/around
execute as @e[tag=zb.foe,distance=..4.5] run function zyntra_beasts:fight/slam with storage zyntra_beasts:t
tag @e[tag=zb.foe] remove zb.foe
particle minecraft:block{block_state:"minecraft:deepslate"} ~ ~.2 ~ 1.4 .1 1.4 .1 60
playsound minecraft:block.deepslate.break neutral @a[distance=..16] ~ ~ ~ 1.4 .6
