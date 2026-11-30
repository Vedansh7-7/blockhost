"""Generates the Talking Villagers datapack (Minecraft 26.3, data pack format 121).

    python tools/make_villagers.py     -> app/datapacks/blockhost_villagers/

Edit the lines below, run this, commit the result. Every topic needs exactly LINES lines per language.
"""
import json
import os
import shutil

LINES = 4
NS = "blockhost_villagers"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "datapacks", NS)

ENGLISH = {
    "none": ["No job yet. I prefer 'between opportunities'.", "Lovely day to stand around, isn't it?",
             "You again! Wipe your boots.", "I had a thought earlier. It's gone now."],
    "nitwit": ["What's a job?", "I counted to four once.", "The cows understand me.", "I like your face. It has eyes."],
    "farmer": ["Who jumped on my wheat? Was it you?", "Carrots are just orange potatoes. Don't argue.",
               "The harvest is good. My back isn't.", "I'll buy your wheat. Again. Somehow."],
    "fisherman": ["I caught one THIS big. You missed it.", "The fish aren't biting. The drowned are.",
                  "Patience is free. Cod is not.", "Smell that? That's success."],
    "shepherd": ["I know every sheep by name. They're all called Steve.", "Pink wool? You have taste.",
                 "Counting sheep is my job and I keep falling asleep.", "Need a bed? Everyone needs a bed."],
    "fletcher": ["Thirty-two sticks for an emerald. I know what I'm doing.", "Arrows don't grow on chickens. Well, half of them do.",
                 "Please stop shooting my target.", "Skeletons get theirs free. It's unfair."],
    "librarian": ["Shh. Some of us are reading.", "I do have Mending. Ask me nicely.",
                  "Break my lectern one more time. I dare you.", "That book is overdue by forty days."],
    "cartographer": ["You're lost, aren't you?", "North is that way. Probably.",
                     "My map shows treasure. My legs say no.", "I drew you on the map. You're the small dot."],
    "cleric": ["I'll take your rotten flesh. Don't ask.", "You look cursed. Have some redstone.",
               "Ender pearls! Throw them away from my window.", "I sense experience in your future."],
    "armorer": ["You're going out dressed like that?", "Diamond looks good on you. Expensive, but good.",
                "That chestplate has seen things.", "Coal first. Then we talk."],
    "weaponsmith": ["Sharp end goes in the zombie.", "The bell is not a toy.",
                    "I made this axe. I'm afraid of it.", "Swing less, aim more."],
    "toolsmith": ["You dug straight down, didn't you?", "A good pickaxe never asks questions.",
                  "Stone tools? In this economy?", "I can fix it. I can't fix you."],
    "butcher": ["The pigs were fine people.", "Rabbit stew? I know a guy. I'm the guy.",
                "Fresh today. Mostly.", "Don't tell the chickens I said hello."],
    "leatherworker": ["Is that real leather? It's beautiful.", "Cows fear me. You may too.",
                      "A saddle! For the horse you don't have.", "I can dye that. Please let me dye that."],
    "mason": ["Nice house. Shame about the cobblestone.", "Everything is clay if you believe.",
              "I chiselled a face. It looked back.", "Dirt is not a building material. Yes, I saw."],
    "baby": ["Tag! You're it!", "Are you a giant?", "Can I ride the golem?", "I'm gonna be a nitwit when I grow up!"],
    "rain": ["I just dried my robe.", "Great. Wet socks. I don't even have feet.",
             "The crops like it. I don't.", "Get inside before the thunder finds you."],
    "night": ["Shouldn't you be in bed?", "Did you hear a groan? That wasn't me.",
              "Close the door. CLOSE THE DOOR.", "Nothing good comes out after dark."],
}

HINGLISH = {
    "none": ["Kaam? Abhi dhoondh raha hu, bhai.", "Bas khade hain, aap sunao.",
             "Phir aa gaye? Joote to saaf kar lo.", "Kuch yaad aaya tha... chhodo, bhool gaya."],
    "nitwit": ["Kaam kya hota hai?", "Ek baar chaar tak ginti ki thi.", "Gaay meri baat samajhti hai.", "Aapka chehra accha hai. Aankhein bhi hain."],
    "farmer": ["Mere gehu pe kaun kooda? Tu tha na?", "Gajar matlab orange aloo. Behes mat kar.",
               "Fasal badhiya hai, kamar nahi.", "Gehu la, emerald le. Simple."],
    "fisherman": ["Itni badi machhli pakdi thi! Tu late ho gaya.", "Machhli nahi, aaj drowned kaat raha hai.",
                  "Sabar free hai, machhli nahi.", "Ye khushboo? Mehnat ki hai."],
    "shepherd": ["Har bhed ka naam pata hai. Sabka naam Sheru hai.", "Pink oon? Choice acchi hai.",
                 "Bhed ginte ginte neend aa jaati hai.", "Bistar chahiye? Sabko chahiye."],
    "fletcher": ["Battees dandi, ek emerald. Dhandha hai bhai.", "Teer murgi pe nahi ugte. Aadhe ugte hain.",
                 "Mere target pe nishana mat laga.", "Skeleton ko teer free milte hain. Ye galat hai."],
    "librarian": ["Shh. Padhai chal rahi hai.", "Mending hai mere paas. Pyaar se maang.",
                  "Ek baar aur lectern toda na, dekh lena.", "Kitaab chaalis din late hai."],
    "cartographer": ["Raasta bhool gaya na?", "North udhar hai. Shayad.",
                     "Naksha kehta hai khazana, taang kehti hai rehne de.", "Tujhe nakshe pe banaya hai. Wo chhota dot."],
    "cleric": ["Sada hua maas de de. Sawaal mat puchh.", "Nazar lagi hai tujhe. Redstone le ja.",
               "Ender pearl meri khidki se door phenk.", "Tere bhavishya mein XP dikh raha hai."],
    "armorer": ["Aise kapde pehen ke bahar jaayega?", "Diamond jach raha hai. Mehenga hai, par jach raha hai.",
                "Is kavach ne bahut kuch dekha hai.", "Pehle koyla, phir baat."],
    "weaponsmith": ["Nukeela hissa zombie mein jaata hai.", "Ghanti khilona nahi hai.",
                    "Kulhadi maine banayi, dar bhi mujhe hi lagta hai.", "Kam ghuma, nishana laga."],
    "toolsmith": ["Seedha neeche khoda na tune?", "Acchi pickaxe sawaal nahi karti.",
                  "Pathar ke auzaar? Is mehengai mein?", "Auzaar theek kar dunga, tujhe nahi."],
    "butcher": ["Suar acche log the.", "Khargosh ka stew? Banda jaanta hu. Main hi hu.",
                "Aaj ka taaza hai. Lagbhag.", "Murgiyon ko mat batana."],
    "leatherworker": ["Asli chamda? Wah!", "Gaay mujhse darti hai.",
                      "Saddle le le. Ghoda baad mein aa jaayega.", "Rang de du? Please rang dene de."],
    "mason": ["Ghar accha hai, cobblestone ne bigaad diya.", "Sab mitti hai, bhai.",
              "Maine chehra taraasha. Usne mujhe dekha.", "Mitti ka ghar? Haan, maine dekha."],
    "baby": ["Pakda! Ab teri baari!", "Aap raakshas ho?", "Golem pe baithna hai!", "Bada hoke nitwit banunga!"],
    "rain": ["Abhi kapde sukhaye the yaar.", "Chai hoti to mazaa aa jaata.",
             "Fasal khush, main nahi.", "Andar chal, bijli giregi."],
    "night": ["Soya nahi abhi tak?", "Kisi ne karaha? Main nahi tha.",
              "Darwaza band kar. BAND KAR!", "Andhere mein sab gadbad hota hai."],
}

assert ENGLISH.keys() == HINGLISH.keys()
for lang in (ENGLISH, HINGLISH):
    for topic, lines in lang.items():
        assert len(lines) == LINES, topic

FUNCTIONS = {
    "load": f"""
scoreboard objectives add bhv_cd dummy
scoreboard objectives add bhv_age dummy
scoreboard objectives add bhv_tmp dummy
kill @e[type=minecraft:text_display,tag=bhv_bubble]
execute unless data storage {NS}:cfg lang run data modify storage {NS}:cfg lang set value "english"
data modify storage {NS}:lines english set value {json.dumps(ENGLISH)}
data modify storage {NS}:lines hinglish set value {json.dumps(HINGLISH)}
schedule function {NS}:loop 1s replace
""",
    "loop": f"""
schedule function {NS}:loop 1s replace
scoreboard players remove @e[type=minecraft:villager,scores={{bhv_cd=1..}}] bhv_cd 1
scoreboard players remove @e[type=minecraft:text_display,tag=bhv_bubble] bhv_age 1
kill @e[type=minecraft:text_display,tag=bhv_bubble,scores={{bhv_age=..0}}]
execute as @a[gamemode=!spectator] at @s run function {NS}:near
""",
    # about once every 6 seconds near a villager; each villager then rests for a while
    "near": f"""
execute store result score #roll bhv_tmp run random value 1..6
execute if score #roll bhv_tmp matches 1 as @e[type=minecraft:villager,distance=..5,sort=nearest,limit=1] unless score @s bhv_cd matches 1.. at @s run function {NS}:speak
""",
    # right-clicking a villager
    "clicked": f"""
advancement revoke @s only {NS}:clicked
execute at @s as @e[type=minecraft:villager,distance=..6,sort=nearest,limit=1] unless score @s bhv_cd matches 12.. at @s run function {NS}:speak
""",
    # run as and at a villager
    "speak": f"""
execute if data entity @s sleeping_pos run return 0
scoreboard players set @s bhv_cd 15
data modify storage {NS}:tmp a set value {{topic:"none"}}
data modify storage {NS}:tmp a.lang set from storage {NS}:cfg lang
data modify storage {NS}:tmp a.topic set string entity @s VillagerData.profession 10
execute store result score #roll bhv_tmp run random value 1..3
execute if score #roll bhv_tmp matches 1 if predicate {NS}:raining run data modify storage {NS}:tmp a.topic set value "rain"
execute if score #roll bhv_tmp matches 2 if predicate {NS}:night run data modify storage {NS}:tmp a.topic set value "night"
execute store result score #age bhv_tmp run data get entity @s Age
execute if score #age bhv_tmp matches ..-1 run data modify storage {NS}:tmp a.topic set value "baby"
execute store result storage {NS}:tmp a.i int 1 run random value 0..{LINES - 1}
data modify storage {NS}:tmp line set from storage {NS}:lines english.none[0]
function {NS}:pick with storage {NS}:tmp a
execute on passengers if entity @s[tag=bhv_bubble] run kill @s
summon minecraft:text_display ~ ~2 ~ {{Tags:["bhv_bubble","bhv_new"],billboard:"center",line_width:150,text:"...",transformation:{{translation:[0f,0.45f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[0.8f,0.8f,0.8f]}}}}
data modify entity @e[type=minecraft:text_display,tag=bhv_new,limit=1] text set from storage {NS}:tmp line
scoreboard players set @e[type=minecraft:text_display,tag=bhv_new] bhv_age 5
ride @e[type=minecraft:text_display,tag=bhv_new,limit=1] mount @s
tag @e[type=minecraft:text_display,tag=bhv_new] remove bhv_new
playsound minecraft:entity.villager.ambient neutral @a[distance=..16] ~ ~ ~ 0.8 1
tellraw @a[distance=..10] [{{text:"<",color:"gray"}},{{selector:"@s",color:"green"}},{{text:"> ",color:"gray"}},{{type:"nbt",storage:"{NS}:tmp",nbt:"line",color:"white"}}]
""",
    "pick": f"""
$data modify storage {NS}:tmp line set from storage {NS}:lines $(lang).$(topic)[$(i)]
""",
    "english": f'data modify storage {NS}:cfg lang set value "english"\nsay Villagers now speak English.',
    "hinglish": f'data modify storage {NS}:cfg lang set value "hinglish"\nsay Villagers ab Hinglish bolenge.',
}

JSONS = {
    "pack.mcmeta": {"pack": {"description": "BlockHost: Talking Villagers", "min_format": 121, "max_format": 121}},
    "data/minecraft/tags/function/load.json": {"values": [f"{NS}:load"]},
    f"data/{NS}/advancement/clicked.json": {
        "criteria": {"clicked": {"trigger": "minecraft:player_interacted_with_entity", "conditions": {
            "entity": {"type": "minecraft:entity_properties", "entity": "this",
                       "predicate": {"minecraft:entity_type": "minecraft:villager"}}}}},
        "rewards": {"function": f"{NS}:clicked"}},
    f"data/{NS}/predicate/raining.json": {"type": "minecraft:weather_check", "raining": True},
    f"data/{NS}/predicate/night.json": {"type": "minecraft:time_check", "clock": "minecraft:overworld",
                                        "period": 24000, "value": {"min": 13000, "max": 23000}},
}


def write(rel, text):
    path = os.path.join(OUT, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.strip() + "\n")


shutil.rmtree(OUT, ignore_errors=True)
for rel, data in JSONS.items():
    write(rel, json.dumps(data, indent=2))
for name, body in FUNCTIONS.items():
    write(f"data/{NS}/function/{name}.mcfunction", body)
print("wrote", OUT)
