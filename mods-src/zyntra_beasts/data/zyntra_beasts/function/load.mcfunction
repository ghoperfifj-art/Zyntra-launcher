scoreboard objectives add zb.id dummy
scoreboard objectives add zb.kind dummy
scoreboard objectives add zb.spot dummy
scoreboard objectives add zb.lvl dummy
scoreboard objectives add zb.xp dummy
scoreboard objectives add zb.need dummy
scoreboard objectives add zb.pts dummy
scoreboard objectives add zb.str dummy
scoreboard objectives add zb.vit dummy
scoreboard objectives add zb.dig dummy
scoreboard objectives add zb.mode dummy
scoreboard objectives add zb.rare dummy
scoreboard objectives add zb.sel dummy
scoreboard objectives add zb.cd dummy
scoreboard objectives add zb.t dummy
scoreboard objectives add zb.stage dummy
scoreboard objectives add zb.low dummy
scoreboard objectives add zb.hunt dummy
scoreboard objectives add zb.prey dummy
scoreboard objectives add zb.faint dummy
scoreboard objectives add zb.gcd dummy
scoreboard objectives add zb.job dummy
scoreboard objectives add zb.si dummy
scoreboard objectives add zb.wait dummy
scoreboard objectives add zb.reach dummy
scoreboard objectives add zb.tier dummy
scoreboard objectives add zb.luck dummy
scoreboard objectives add zb.dt dummy
scoreboard objectives add zb.quiet dummy
scoreboard objectives add zb.heal dummy
scoreboard objectives add zb.ver dummy
scoreboard objectives add zb.step dummy
scoreboard objectives add zb.pose dummy
scoreboard objectives add zb.phase dummy
scoreboard objectives add zb.den dummy
scoreboard objectives add zb.order trigger
scoreboard players set #2 zb.t 2
scoreboard players set #3 zb.t 3
scoreboard players set #4 zb.t 4
scoreboard players set #5 zb.t 5
scoreboard players set #6 zb.t 6
scoreboard players set #8 zb.t 8
scoreboard players set #10 zb.t 10
scoreboard players set #12 zb.t 12
scoreboard players set #15 zb.t 15
scoreboard players set #20 zb.t 20
scoreboard players set #40 zb.t 40
execute unless score #next zb.id matches 0.. run scoreboard players set #next zb.id 0
scoreboard players add #now zb.t 0
scoreboard players set #some zb.t 0
scoreboard players set #ver zb.t 2
execute if score #told zb.t matches 1 run function zyntra_beasts:quiet/off
bossbar add zyntra_beasts:gromm {translate:"zyntra_beasts.boss.gromm",color:"#4fe8d4"}
bossbar add zyntra_beasts:ignar {translate:"zyntra_beasts.boss.ignar",color:"#ff8a2a"}
bossbar add zyntra_beasts:krista {translate:"zyntra_beasts.boss.krista",color:"#8fe0ff"}
bossbar add zyntra_beasts:rotroot {translate:"zyntra_beasts.boss.rotroot",color:"#8dff4a"}
bossbar add zyntra_beasts:voltar {translate:"zyntra_beasts.boss.voltar",color:"#ffe04a"}
bossbar set zyntra_beasts:gromm color blue
bossbar set zyntra_beasts:gromm style notched_10
bossbar set zyntra_beasts:gromm players
bossbar set zyntra_beasts:ignar color red
bossbar set zyntra_beasts:ignar style notched_10
bossbar set zyntra_beasts:ignar players
bossbar set zyntra_beasts:krista color white
bossbar set zyntra_beasts:krista style notched_10
bossbar set zyntra_beasts:krista players
bossbar set zyntra_beasts:rotroot color green
bossbar set zyntra_beasts:rotroot style notched_10
bossbar set zyntra_beasts:rotroot players
bossbar set zyntra_beasts:voltar color yellow
bossbar set zyntra_beasts:voltar style notched_10
bossbar set zyntra_beasts:voltar players
schedule function zyntra_beasts:every/2 1t replace
schedule function zyntra_beasts:every/4 2t replace
schedule function zyntra_beasts:every/5 3t replace
schedule function zyntra_beasts:every/10 5t replace
schedule function zyntra_beasts:every/20 9t replace
schedule function zyntra_beasts:every/40 17t replace
data modify storage zyntra_beasts:k hp set value ["","","","","","","","","","","","","","","","","","","","",""]
data modify storage zyntra_beasts:k xp set value ["","","","","","","","","","","","","","","","","","","","",""]
data modify storage zyntra_beasts:k face set value ["","","","","","","","","","","","","","","","","","","","","","","","","","",""]
data modify storage zyntra_beasts:k color set value ["white","#4fe8d4","#ff9a3c","#9adcff","#a4e05a","#8ea6ff","#e8e2da","#ffb765","#ff6a5a"]
data modify storage zyntra_beasts:k name set value [{text:""},{translate:"entity.zyntra_beasts.stonemaw",color:"#4fe8d4"},{translate:"entity.zyntra_beasts.firemane",color:"#ff9a3c"},{translate:"entity.zyntra_beasts.frostfang",color:"#9adcff"},{translate:"entity.zyntra_beasts.woodward",color:"#a4e05a"},{translate:"entity.zyntra_beasts.stormwing",color:"#8ea6ff"},{translate:"entity.minecraft.wolf",color:"#e8e2da"},{translate:"entity.minecraft.cat",color:"#ffb765"},{translate:"entity.minecraft.parrot",color:"#ff6a5a"}]
data modify storage zyntra_beasts:k gift set value [{text:""},{translate:"zyntra_beasts.gift.stonemaw"},{translate:"zyntra_beasts.gift.firemane"},{translate:"zyntra_beasts.gift.frostfang"},{translate:"zyntra_beasts.gift.woodward"},{translate:"zyntra_beasts.gift.stormwing"},{translate:"zyntra_beasts.gift.wolf"},{translate:"zyntra_beasts.gift.cat"},{translate:"zyntra_beasts.gift.parrot"}]
