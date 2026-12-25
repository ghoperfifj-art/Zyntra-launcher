function zyntra_beasts:fx/ring/teal_13
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-8.5 ~.2 ~-9.8 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-1.1 ~.2 ~-13.0 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~6.7 ~.2 ~-11.1 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~12.0 ~.2 ~-5.0 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~12.7 ~.2 ~3.0 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~8.5 ~.2 ~9.8 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~1.1 ~.2 ~13.0 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-6.7 ~.2 ~11.1 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-12.0 ~.2 ~5.0 .3 .2 .3 .1 5
particle minecraft:block{block_state:"minecraft:deepslate_tiles"} ~-12.7 ~.2 ~-3.0 .3 .2 .3 .1 5
execute as @a[distance=11.4..14.4,gamemode=!creative,gamemode=!spectator,nbt={OnGround:1b}] run damage @s 7 minecraft:mob_attack by @n[tag=zb.now]
execute as @e[tag=zb.pet,distance=11.4..14.4] run damage @s 3.5 minecraft:mob_attack by @n[tag=zb.now]
