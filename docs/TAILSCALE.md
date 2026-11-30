# Playing over the internet with Tailscale

BlockHost is built for a LAN (same Wi-Fi). Tailscale lets friends who are **not** on your
Wi-Fi join anyway, for free, by putting everyone on one small private network. It also works
through many restrictive firewalls (it falls back to HTTPS on port 443).

- **Free** for a personal group, no VPS and no credit card.
- The server stays **private**: only people you invite can reach it. Nothing is exposed to the
  public internet (Tailscale's public "Funnel" feature is HTTPS-only and cannot expose a game port).
- **Everyone installs Tailscale** — the host and each player. That is the one trade-off versus a
  public relay.

This guide uses **node sharing** (Option B): you share only the host machine, so your other
devices (phone, other laptops) stay invisible to the people you invite. Good when you'll later
add colleagues you don't want seeing your whole network.

---

## Host: one-time setup

1. **Install Tailscale** on the laptop that will host: <https://tailscale.com/download>.
   Sign in with any account (Google / Microsoft / GitHub / email). The laptop gets a
   `100.x.x.x` address.

2. **Allow the game port for Tailscale only.** Windows may classify your Wi-Fi as a *Public*
   network, which blocks incoming connections. Open **PowerShell as Administrator** and run this
   once (it opens port 25565 *only* to the Tailscale range, not the public internet):

   ```powershell
   New-NetFirewallRule -DisplayName "BlockHost Tailscale" -Direction Inbound -Protocol TCP `
     -LocalPort 25565 -RemoteAddress 100.64.0.0/10 -Action Allow -Profile Any
   ```

   If your group uses a non-default server port, change `25565` to match.

3. **Find your Tailscale address**, you'll give this to friends:

   ```
   tailscale ip -4
   ```
   (or read the `100.x.x.x` shown in the Tailscale app).

## Host: share the machine with each friend (Option B)

1. Go to the admin console: <https://login.tailscale.com/admin/machines>
2. Find the host laptop → **⋯** menu → **Share…**
3. Copy the generated **share link** and send it to the friend.
4. Repeat per friend, or reuse a reusable share link.

Sharing exposes **only this one machine**. Your other Tailscale devices stay hidden from them.

## Each friend: one-time setup

1. Install Tailscale: <https://tailscale.com/download>, and sign in with **their own** account
   (this keeps their network separate from yours).
2. Open the **share link** you sent and accept it. The host machine now appears in their Tailscale.
3. Keep Tailscale running (connected) whenever they want to play.

## Every session

1. Host clicks **START HOSTING** in BlockHost as usual.
2. Friends open Minecraft → **Multiplayer → Add Server** → enter the host's **`100.x.x.x`**
   address. Everyone must be on Minecraft **Java 26.3**.

## Keep it safe

- Leave **online mode ON** (BlockHost → WORLD) so only real Minecraft accounts can join.
- Optionally turn on the **whitelist** (WORLD screen) and add names in the console with
  `whitelist add <name>` — defence in depth on top of the invite-only network.
- Only people you shared the machine with can reach it; remove access any time in the admin
  console under the host machine's **Sharing** settings.

## Troubleshooting

- **Can't connect:** confirm both devices show **Connected** in Tailscale, and that the friend
  typed the `100.x.x.x` address, not the old `192.168.x` LAN one.
- **Connection refused / timeout:** re-run the firewall command from step 2 in an **Administrator**
  PowerShell, and make sure BlockHost says the server is up.
- **Works for some, not others:** each friend needs to accept their **own** share link and be
  connected in Tailscale.

## Alternatives

- **ZeroTier** — same idea as Tailscale (private network, install per person), free.
- **Radmin VPN / Hamachi** — older virtual-LAN tools, Windows-only, no accounts, clunkier.
- **A free VPS + SSH tunnel** (see `INTERNET-HOSTING-SSH.md`) — friends install nothing, but you
  manage a server. Oracle Cloud's *Always Free* tier can stay free beyond the 30-day trial only if
  you choose Always-Free-eligible shapes and upgrade to Pay As You Go (which stays at $0 within the
  free limits).
