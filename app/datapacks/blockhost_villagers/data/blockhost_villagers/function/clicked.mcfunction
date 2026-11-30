advancement revoke @s only blockhost_villagers:clicked
execute at @s as @e[type=minecraft:villager,distance=..6,sort=nearest,limit=1] unless score @s bhv_cd matches 12.. at @s run function blockhost_villagers:speak
