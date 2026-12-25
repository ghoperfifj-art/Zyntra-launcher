function zyntra_beasts:fx/ring/teal_8
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-3.3 ~.2 ~7.3 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-7.0 ~.2 ~3.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-7.9 ~.2 ~-0.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-5.9 ~.2 ~-5.4 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-1.6 ~.2 ~-7.8 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~3.3 ~.2 ~-7.3 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~7.0 ~.2 ~-3.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~7.9 ~.2 ~0.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~5.9 ~.2 ~5.4 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~1.6 ~.2 ~7.8 .3 .2 .3 .1 5
execute as @a[distance=6.4..9.4,gamemode=!creative,gamemode=!spectator,nbt={OnGround:1b}] run damage @s 7 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=6.4..9.4] run damage @s 3.5 minecraft:mob_attack by @n[tag=zb.now]
