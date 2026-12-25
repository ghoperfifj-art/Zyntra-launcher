scoreboard players set #add zb.t 2
execute if block ~ ~ ~ #minecraft:needs_iron_tool run scoreboard players set #add zb.t 5
execute if block ~ ~ ~ #minecraft:needs_diamond_tool run scoreboard players set #add zb.t 9
execute if score #luck zb.t matches 0 run loot give @a[tag=zb.own,limit=1] mine ~ ~ ~ minecraft:netherite_pickaxe
execute if score #luck zb.t matches 1 run loot give @a[tag=zb.own,limit=1] mine ~ ~ ~ minecraft:netherite_pickaxe[minecraft:enchantments={"minecraft:fortune":1}]
execute if score #luck zb.t matches 2 run loot give @a[tag=zb.own,limit=1] mine ~ ~ ~ minecraft:netherite_pickaxe[minecraft:enchantments={"minecraft:fortune":2}]
execute if score #luck zb.t matches 3 run loot give @a[tag=zb.own,limit=1] mine ~ ~ ~ minecraft:netherite_pickaxe[minecraft:enchantments={"minecraft:fortune":3}]
particle minecraft:block{block_state:"minecraft:stone"} ~ ~ ~ .3 .3 .3 .1 24
playsound minecraft:block.stone.break block @a[distance=..16] ~ ~ ~ 1 .9
setblock ~ ~ ~ minecraft:air
execute as @a[tag=zb.own,limit=1] at @s run playsound minecraft:entity.item.pickup player @s ~ ~ ~ .5 1.4
