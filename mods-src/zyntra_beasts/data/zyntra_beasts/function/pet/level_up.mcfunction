scoreboard players operation @s zb.xp -= @s zb.need
scoreboard players add @s zb.lvl 1
scoreboard players add @s zb.pts 1
function zyntra_beasts:pet/need
function zyntra_beasts:pet/apply
function zyntra_beasts:pet/heal
function zyntra_beasts:pet/name
scoreboard players operation #lvl zb.t = @s zb.lvl
particle minecraft:totem_of_undying ~ ~.8 ~ .5 .5 .5 .25 40
playsound minecraft:entity.player.levelup neutral @a[distance=..24] ~ ~ ~ 1 1.2
execute on owner run tellraw @s {translate:"zyntra_beasts.say.level",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true},{score:{name:"#lvl",objective:"zb.t"}}],color:"gold"}
execute if score @s zb.kind matches ..5 if score @s zb.lvl matches 7 on owner run tellraw @s {translate:"zyntra_beasts.say.steel",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"gray"}
execute if score @s zb.kind matches ..5 if score @s zb.lvl matches 14 on owner run tellraw @s {translate:"zyntra_beasts.say.gold",with:[{nbt:"name",storage:"zyntra_beasts:w",interpret:true}],color:"yellow"}
execute if score @s zb.lvl matches ..19 if score @s zb.xp >= @s zb.need run function zyntra_beasts:pet/level_up
