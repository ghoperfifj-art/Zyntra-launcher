particle minecraft:explosion_emitter ~ ~1.6 ~
particle minecraft:totem_of_undying ~ ~1.6 ~ 1 1 1 .5 120
playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1.4 0.8
playsound minecraft:ui.toast.challenge_complete master @a[distance=..48] ~ ~ ~ 1 1
summon minecraft:experience_orb ~1 ~1 ~0 {Value:60}
summon minecraft:experience_orb ~-1 ~1 ~0 {Value:60}
summon minecraft:experience_orb ~0 ~1 ~1 {Value:60}
summon minecraft:experience_orb ~0 ~1 ~-1 {Value:60}
summon minecraft:experience_orb ~0.7 ~1 ~0.7 {Value:60}
summon minecraft:experience_orb ~-0.7 ~1 ~-0.7 {Value:60}
kill @s
