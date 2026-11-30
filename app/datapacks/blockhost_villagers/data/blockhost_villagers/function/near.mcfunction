execute store result score #roll bhv_tmp run random value 1..6
execute if score #roll bhv_tmp matches 1 as @e[type=minecraft:villager,distance=..5,sort=nearest,limit=1] unless score @s bhv_cd matches 1.. at @s run function blockhost_villagers:speak
