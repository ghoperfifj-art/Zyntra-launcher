# a blow takes a second: the arm goes up, comes down and rests
execute if score #blow zb.t matches ..1 run scoreboard players set #f zb.t 9
execute if score #blow zb.t matches 2 run scoreboard players set #f zb.t 10
execute if score #blow zb.t matches 3.. run scoreboard players set #f zb.t 11
