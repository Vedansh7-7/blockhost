execute if data entity @s sleeping_pos run return 0
scoreboard players set @s bhv_cd 15
data modify storage blockhost_villagers:tmp a set value {topic:"none"}
data modify storage blockhost_villagers:tmp a.lang set from storage blockhost_villagers:cfg lang
data modify storage blockhost_villagers:tmp a.topic set string entity @s VillagerData.profession 10
execute store result score #roll bhv_tmp run random value 1..3
execute if score #roll bhv_tmp matches 1 if predicate blockhost_villagers:raining run data modify storage blockhost_villagers:tmp a.topic set value "rain"
execute if score #roll bhv_tmp matches 2 if predicate blockhost_villagers:night run data modify storage blockhost_villagers:tmp a.topic set value "night"
execute store result score #age bhv_tmp run data get entity @s Age
execute if score #age bhv_tmp matches ..-1 run data modify storage blockhost_villagers:tmp a.topic set value "baby"
execute store result storage blockhost_villagers:tmp a.i int 1 run random value 0..3
data modify storage blockhost_villagers:tmp line set from storage blockhost_villagers:lines english.none[0]
function blockhost_villagers:pick with storage blockhost_villagers:tmp a
execute on passengers if entity @s[tag=bhv_bubble] run kill @s
summon minecraft:text_display ~ ~2 ~ {Tags:["bhv_bubble","bhv_new"],billboard:"center",line_width:150,text:"...",transformation:{translation:[0f,0.45f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[0.8f,0.8f,0.8f]}}
data modify entity @e[type=minecraft:text_display,tag=bhv_new,limit=1] text set from storage blockhost_villagers:tmp line
scoreboard players set @e[type=minecraft:text_display,tag=bhv_new] bhv_age 5
ride @e[type=minecraft:text_display,tag=bhv_new,limit=1] mount @s
tag @e[type=minecraft:text_display,tag=bhv_new] remove bhv_new
playsound minecraft:entity.villager.ambient neutral @a[distance=..16] ~ ~ ~ 0.8 1
tellraw @a[distance=..10] [{text:"<",color:"gray"},{selector:"@s",color:"green"},{text:"> ",color:"gray"},{type:"nbt",storage:"blockhost_villagers:tmp",nbt:"line",color:"white"}]
