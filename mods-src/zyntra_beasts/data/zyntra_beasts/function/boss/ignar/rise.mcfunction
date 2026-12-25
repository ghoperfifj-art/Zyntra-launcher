title @a[distance=..40] times 8 50 20
title @a[distance=..40] subtitle {translate:"zyntra_beasts.boss.ignar.title",color:"gray"}
title @a[distance=..40] title {translate:"entity.zyntra_beasts.ignar",color:"#ff8a2a",bold:true}
execute store result bossbar zyntra_beasts:ignar max run attribute @s minecraft:max_health get
bossbar set zyntra_beasts:ignar visible true
