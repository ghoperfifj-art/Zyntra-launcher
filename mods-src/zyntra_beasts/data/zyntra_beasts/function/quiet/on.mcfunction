schedule function zyntra_beasts:quiet/off 400t replace
execute if score #told zb.t matches 1 run return 0
execute store result score #rule zb.t run gamerule minecraft:send_command_feedback
execute if score #rule zb.t matches 0 run return 0
scoreboard players set #told zb.t 1
gamerule minecraft:send_command_feedback false
