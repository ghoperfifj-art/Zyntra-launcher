summon minecraft:falling_block ~0 ~13 ~0 {BlockState:{Name:"minecraft:deepslate"},Time:1,CancelDrop:1b,DropItem:0b,HurtEntities:1b,FallHurtAmount:1.2f,FallHurtMax:12}
summon minecraft:falling_block ~1 ~13 ~0 {BlockState:{Name:"minecraft:cobbled_deepslate"},Time:1,CancelDrop:1b,DropItem:0b,HurtEntities:1b,FallHurtAmount:1.2f,FallHurtMax:12}
summon minecraft:falling_block ~0 ~13 ~1 {BlockState:{Name:"minecraft:cobbled_deepslate"},Time:1,CancelDrop:1b,DropItem:0b,HurtEntities:1b,FallHurtAmount:1.2f,FallHurtMax:12}
summon minecraft:falling_block ~-2.4 ~13 ~1.6 {BlockState:{Name:"minecraft:deepslate"},Time:1,CancelDrop:1b,DropItem:0b,HurtEntities:1b,FallHurtAmount:1.2f,FallHurtMax:12}
summon minecraft:falling_block ~2 ~13 ~-2.6 {BlockState:{Name:"minecraft:tuff"},Time:1,CancelDrop:1b,DropItem:0b,HurtEntities:1b,FallHurtAmount:1.2f,FallHurtMax:12}
function zyntra_beasts:fx/ring/teal_1_6
playsound minecraft:block.deepslate.break hostile @a[distance=..20] ~ ~ ~ 1.4 0.5
