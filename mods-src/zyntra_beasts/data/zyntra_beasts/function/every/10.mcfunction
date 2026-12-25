schedule function zyntra_beasts:every/10 10t replace
execute as @e[tag=zb.ice] at @s run function zyntra_beasts:fight/thaw
execute as @e[tag=zb.pet,tag=!zb.fainted] at @s run function zyntra_beasts:pet/health
execute as @e[tag=zb.guard,tag=!zb.fainted] at @s run function zyntra_beasts:fight/guard
execute as @a at @s if entity @e[tag=zb.pet,distance=..26,limit=1] run advancement revoke @s only zyntra_beasts:senses
execute as @e[tag=zb.boss,tag=!zb.sleep] at @s run function zyntra_beasts:boss/bar
execute if score #bars zb.t matches 1 unless entity @e[tag=zb.boss,tag=!zb.sleep,limit=1] run function zyntra_beasts:boss/bars_off
