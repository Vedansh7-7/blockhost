# Changelog

## 0.4.0 (2026-11-30)
- **RESUME**: if BlockHost is closed before the final save finishes, it now recognises its own
  unfinished session and offers RESUME (continue from this laptop) or USE DRIVE COPY, instead of
  looking like someone else is hosting.
- **Unsaved-world backup**: before Drive's copy ever replaces a world this laptop never saved,
  the local world is moved into a `recovered` folder (BlockHost never deletes it).
- **One BlockHost per laptop**: opening it twice is refused, so two windows can't fight over one world.
- **Add-on: Talking villagers** (WORLD > Add-ons) — villagers say original lines in a speech bubble
  and in chat, with English and Hinglish, and profession / rain / night / baby variants. It's a
  datapack stored inside the world, so friends install nothing. Original content, not based on any
  paid or third-party add-on.

## 0.3.0 (2026-11-22)
- New WORLD screen: difficulty, default game mode, PvP, keep items on death, hardcore,
  server name, max players, spawn protection, view distance, whitelist. Stored with the group, applies to every host.
- START NEW WORLD with your own seed and world type (Normal, Large Biomes, Amplified, Flat)
- The previous world is kept as the OLD WORLD and can be switched back at any time
- Shows the current world's seed
- Fix: Minecraft 26.3 turns the whitelist on by default; BlockHost now controls it explicitly

## 0.2.0 (2026-11-21)
- macOS support (Apple Silicon and Intel builds via CI)
- Minecraft EULA prompt before the first start
- Per-group "online mode" option (on by default for new groups)
- Server startup failures (corrupt world, busy port, low memory) are detected in seconds

## 0.1.0
- First version: Drive-backed lock with heartbeat, takeover and fencing; encrypted world saves; pixel UI
