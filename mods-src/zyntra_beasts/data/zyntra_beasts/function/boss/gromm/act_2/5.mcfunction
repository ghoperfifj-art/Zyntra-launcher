function zyntra_beasts:fx/ring/teal_5_5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~3.0 ~.2 ~4.6 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-0.3 ~.2 ~5.5 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-3.5 ~.2 ~4.3 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-5.3 ~.2 ~1.4 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-5.1 ~.2 ~-2.0 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-3.0 ~.2 ~-4.6 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~0.3 ~.2 ~-5.5 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~3.5 ~.2 ~-4.3 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~5.3 ~.2 ~-1.4 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~5.1 ~.2 ~2.0 .3 .2 .3 .1 5
execute as @a[distance=3.9..6.9,gamemode=!creative,gamemode=!spectator,nbt={OnGround:1b}] run damage @s 7 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=3.9..6.9] run damage @s 3.5 minecraft:mob_attack by @n[tag=zb.now]
