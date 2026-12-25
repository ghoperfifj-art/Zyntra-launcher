title @a[distance=..40] times 8 50 20
title @a[distance=..40] subtitle {translate:"zyntra_beasts.boss.krista.title",color:"gray"}
title @a[distance=..40] title {translate:"entity.zyntra_beasts.krista",color:"#8fe0ff",bold:true}
execute store result bossbar zyntra_beasts:krista max run attribute @s minecraft:max_health get
bossbar set zyntra_beasts:krista visible true
