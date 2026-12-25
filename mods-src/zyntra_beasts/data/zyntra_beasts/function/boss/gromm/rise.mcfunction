title @a[distance=..40] times 8 50 20
title @a[distance=..40] subtitle {translate:"zyntra_beasts.boss.gromm.title",color:"gray"}
title @a[distance=..40] title {translate:"entity.zyntra_beasts.gromm",color:"#4fe8d4",bold:true}
execute store result bossbar zyntra_beasts:gromm max run attribute @s minecraft:max_health get
bossbar set zyntra_beasts:gromm visible true
