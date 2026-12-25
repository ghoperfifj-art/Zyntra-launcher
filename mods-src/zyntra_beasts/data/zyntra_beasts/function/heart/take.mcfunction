scoreboard players set #ate zb.t 0
execute if score #ate zb.t matches 0 if items entity @s weapon.mainhand zyntra_beasts:heart_gromm store success score #ate zb.t run clear @s zyntra_beasts:heart_gromm 1
execute if score #ate zb.t matches 0 if items entity @s weapon.mainhand zyntra_beasts:heart_ignar store success score #ate zb.t run clear @s zyntra_beasts:heart_ignar 1
execute if score #ate zb.t matches 0 if items entity @s weapon.mainhand zyntra_beasts:heart_krista store success score #ate zb.t run clear @s zyntra_beasts:heart_krista 1
execute if score #ate zb.t matches 0 if items entity @s weapon.mainhand zyntra_beasts:heart_rotroot store success score #ate zb.t run clear @s zyntra_beasts:heart_rotroot 1
execute if score #ate zb.t matches 0 if items entity @s weapon.mainhand zyntra_beasts:heart_voltar store success score #ate zb.t run clear @s zyntra_beasts:heart_voltar 1
execute if score #ate zb.t matches 1 as @e[tag=zb.this,limit=1] at @s run function zyntra_beasts:heart/grow
