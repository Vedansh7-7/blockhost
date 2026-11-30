# Talking Villagers (BlockHost add-on)

A vanilla datapack for Minecraft Java 26.3. Villagers say short, original lines in a speech
bubble above their head and in chat, when a player is nearby or right-clicks them.

- Lines vary by profession (farmer, librarian, cleric, …) plus nitwit, baby, rain and night variants.
- Two languages: English and Hinglish. Switch in-game with `/function blockhost_villagers:english`
  or `/function blockhost_villagers:hinglish`.
- Pure datapack: no mods, no resource pack, no AI, nothing for players to install.

BlockHost installs and removes this automatically via **WORLD → Add-ons → Talking villagers**.
To use it by hand, drop this folder into a world's `datapacks/` folder and run `/reload`.

**Do not edit the `.mcfunction` files directly** — they are generated. Edit the lines in
`tools/make_villagers.py` and run `python tools/make_villagers.py`.

This is original content written for BlockHost. It is not based on, and does not copy, any
paid or third-party add-on. Licensed under the repository's MIT license.
