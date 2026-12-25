# the sheet in the hand turns into a real map; where no hall is to be found it stays as it was
$item replace entity @s $(slot) with minecraft:buried_treasure_map[item_name={translate:"zyntra_beasts.map.name",color:"gold"}]
$execute at @s run item modify entity @s $(slot) {type:"minecraft:exploration_map",destination:"#zyntra_beasts:on_hall_maps",decoration:"minecraft:red_x",zoom:2,search_radius:60,skip_existing_chunks:true}
$execute if items entity @s $(slot) *[minecraft:map_id] run return run function zyntra_beasts:map/done
$item replace entity @s $(slot) with zyntra_beasts:hall_map
title @s actionbar {translate:"zyntra_beasts.say.nomap",color:"gray"}
