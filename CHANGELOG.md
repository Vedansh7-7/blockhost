# Changelog

## 0.7.0 (2026-12-03)
- **Several groups on one laptop**: the group name in the top bar is now a switcher. Join or create
  more groups (say, one world per friend group) and switch between them whenever you're not hosting.
  Each group keeps its own login, local world and unfinished-session marker, so worlds never mix.
  Your existing group is adopted in place; its world isn't moved or re-downloaded.
- **Leave group** now removes only the current group.
- Releases are Windows-only for now; Mac builds are paused and will return later.

## 0.6.0 (2026-12-01)
- **HOST ON INTERNET**: a second way to host, through Tailscale, next to START HOSTING (same Wi-Fi).
  Friends see the Tailscale address first while you host this way.
- **Setup walkthrough**: the first time you host on the internet, a full-window, seven-stop quest map
  walks you from your house to your friends' camp. Each stop shows a picture of the real screen with a
  pointer on what to click, uses your real computer name and address, and checks live whether you've
  installed Tailscale, signed in and opened the firewall. Original pixel art and synthesised sound
  only. Next / Back / Skip, arrow keys and Esc, and it respects reduced motion.
- **SETTINGS** (was OPTIONS) now has tabs. *Internet hosting* shows Tailscale status and has
  Show walkthrough and Open Tailscale admin.
- BlockHost can open a firewall rule that admits **Tailscale peers only** (one admin prompt).

## 0.5.0 (2026-11-30)
- **Tailscale address shown in-app**: the JOIN ADDRESS box now lists both the LAN (`192.168.x`)
  and the Internet (Tailscale `100.x`) address of the host, so remote friends get the right one
  without running `tailscale ip` by hand.
- **Self-update**: BlockHost checks GitHub on launch and shows an "update available" banner.
  **Update now** downloads the new build and (on Windows) restarts into it — no reinstall. macOS
  downloads the new build and reveals it to drop into Applications.
- **OPTIONS** gained *Share via Tailscale* (opens the admin console) and *Check for updates*.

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
