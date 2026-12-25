function zyntra_beasts:pet/name
execute if score #o zb.t matches 1 run function zyntra_beasts:order/follow
execute if score #o zb.t matches 3 run function zyntra_beasts:order/mine
execute if score #o zb.t matches 4 run function zyntra_beasts:order/wait
execute if score #o zb.t matches 5 run function zyntra_beasts:order/call
execute if score #o zb.t matches 6 run function zyntra_beasts:order/ore
execute if score #o zb.t matches 11 run function zyntra_beasts:order/str
execute if score #o zb.t matches 12 run function zyntra_beasts:order/vit
execute if score #o zb.t matches 13 run function zyntra_beasts:order/dig
execute if score #o zb.t matches 2 if score @s zb.kind matches ..6 run function zyntra_beasts:order/defend
