function zyntra_beasts:fx/ring/teal_10_5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-10.4 ~.2 ~1.5 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-9.3 ~.2 ~-4.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-4.6 ~.2 ~-9.4 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~1.8 ~.2 ~-10.3 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~7.5 ~.2 ~-7.3 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~10.4 ~.2 ~-1.5 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~9.3 ~.2 ~4.9 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~4.6 ~.2 ~9.4 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-1.8 ~.2 ~10.3 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-7.5 ~.2 ~7.3 .3 .2 .3 .1 5
execute as @a[distance=8.9..11.9,gamemode=!creative,gamemode=!spectator,nbt={OnGround:1b}] run damage @s 7 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=8.9..11.9] run damage @s 3.5 minecraft:mob_attack by @n[tag=zb.now]
