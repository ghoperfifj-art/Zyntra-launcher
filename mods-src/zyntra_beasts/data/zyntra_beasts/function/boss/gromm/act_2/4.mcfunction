function zyntra_beasts:fx/ring/teal_3
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~3.0 ~.2 ~0.0 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~2.4 ~.2 ~1.8 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~0.9 ~.2 ~2.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-0.9 ~.2 ~2.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-2.4 ~.2 ~1.8 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-3.0 ~.2 ~0.0 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-2.4 ~.2 ~-1.8 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-0.9 ~.2 ~-2.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~0.9 ~.2 ~-2.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~2.4 ~.2 ~-1.8 .3 .2 .3 .1 5
execute as @a[distance=1.4..4.4,gamemode=!creative,gamemode=!spectator,nbt={OnGround:1b}] run damage @s 7 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=1.4..4.4] run damage @s 3.5 minecraft:mob_attack by @n[tag=zb.now]
