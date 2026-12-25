title @a[distance=..40] times 8 50 20
title @a[distance=..40] subtitle {translate:"zyntra_beasts.boss.rotroot.title",color:"gray"}
title @a[distance=..40] title {translate:"entity.zyntra_beasts.rotroot",color:"#8dff4a",bold:true}
execute store result bossbar zyntra_beasts:rotroot max run attribute @s minecraft:max_health get
bossbar set zyntra_beasts:rotroot visible true
