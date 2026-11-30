# Hosting over the internet with an SSH tunnel

BlockHost is built for LAN (same Wi-Fi). If a firewall (e.g. FortiGate) blocks the normal
Minecraft port but **allows outbound SSH (port 22)**, you can still let internet friends join by
tunnelling the server through a machine that has a public IP.

> ⚠️ Only do this on a network where you're allowed to. Tunnelling past a **school or company**
> firewall usually breaks their acceptable-use policy. On your own home network it's fine.

## What you need
- A **relay machine with a public IP** — a cheap VPS (Hetzner, DigitalOcean, Oracle free tier, …).
- SSH access to it.

## One-time setup on the relay (VPS)
Allow SSH to open ports that listen on all interfaces. Edit `/etc/ssh/sshd_config`:
```
GatewayPorts clientspecified
```
Then `sudo systemctl restart ssh`. Open port **25565** in the VPS firewall/security group (TCP).

## Each time you host
1. In BlockHost, click **START HOSTING** as usual. The server now runs on your laptop at
   `localhost:25565`.
2. In a terminal on the **host laptop**, open the reverse tunnel:
   ```
   ssh -N -R 0.0.0.0:25565:localhost:25565 user@YOUR_VPS_IP
   ```
   - `-R` forwards the VPS's port 25565 back to your laptop's server.
   - `-N` means "don't run a shell, just tunnel."
   - Leave this terminal open while you play. Your laptop dialled **out** on port 22, which the
     firewall allows, so FortiGate doesn't block it.
3. Friends connect in Minecraft to **`YOUR_VPS_IP`** (Multiplayer → Add Server). They need the
   same version (26.3) and nothing else.
4. To stop: close the SSH terminal (Ctrl+C), then **STOP & SAVE** in BlockHost.

## Make the tunnel sturdier (optional)
`autossh` reconnects automatically if the link drops:
```
autossh -M 0 -N -R 0.0.0.0:25565:localhost:25565 user@YOUR_VPS_IP
```
Add to `~/.ssh/config` on the laptop so you don't retype it:
```
Host mc-relay
    HostName YOUR_VPS_IP
    User user
    ServerAliveInterval 30
    ServerAliveCountMax 3
    RemoteForward 0.0.0.0:25565 localhost:25565
```
Then just: `autossh -M 0 -N mc-relay`

## Notes
- **Keep online-mode ON** (WORLD screen) when you're exposed to the internet, so only real
  Minecraft accounts can join. Consider the **whitelist** too.
- The VPS only relays traffic; the world still lives on your laptop and in Drive as usual.
- Latency is your laptop → VPS → friends, so pick a VPS region near your group.
- This is a manual add-on to BlockHost, not a built-in feature. If you later want BlockHost to
  open and close the tunnel for you, that can be added.
