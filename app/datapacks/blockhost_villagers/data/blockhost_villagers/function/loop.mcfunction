schedule function blockhost_villagers:loop 1s replace
scoreboard players remove @e[type=minecraft:villager,scores={bhv_cd=1..}] bhv_cd 1
scoreboard players remove @e[type=minecraft:text_display,tag=bhv_bubble] bhv_age 1
kill @e[type=minecraft:text_display,tag=bhv_bubble,scores={bhv_age=..0}]
execute as @a[gamemode=!spectator] at @s run function blockhost_villagers:near
