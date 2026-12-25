schedule function zyntra_beasts:every/4 4t replace
scoreboard players add #beat zb.t 1
execute if score #beat zb.t matches 2.. run scoreboard players set #beat zb.t 0
execute as @e[tag=zb.dressed,tag=!zb.fiend] at @s run function zyntra_beasts:body/look
execute unless entity @e[tag=zb.fiend,limit=1] run return run function zyntra_beasts:every/4_pets
scoreboard players add #blow zb.t 1
execute if score #blow zb.t matches 5.. run scoreboard players set #blow zb.t 0
execute as @e[tag=zb.fiend,tag=!zb.sleep] at @s run function zyntra_beasts:foe/look
function zyntra_beasts:every/4_pets
