# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

(Desktop app: an HTML/CSS/JS interface rendered in a native window by pywebview — Edge WebView2 on
Windows, WKWebView on macOS — and packaged with PyInstaller. No browser chrome, no mobile target.)

## Users

A small group of **teen gamer friends** who play Minecraft Java Edition together. They are
comfortable with the game itself but not with networking, firewalls or VPNs. Any one of them may
host the shared world. Adult colleagues may be invited later, but the primary reader is the teen
friend.

## Product Purpose

BlockHost lets one shared Minecraft world be hosted by whichever friend is available, without a
paid server. The world lives encrypted in the group owner's Google Drive; a lock with a heartbeat
guarantees only one laptop hosts at a time. Success: friends play the same world, never lose
progress, and never need to understand how it works.

The **walkthrough** (this surface) teaches a host, step by step, how to set up internet play with
Tailscale the first time they choose internet hosting, so friends who are not on the same Wi-Fi
can join. Success: a teen who has never heard of Tailscale finishes setup without asking anyone.

## Positioning

Not a server host and not a mod: a launcher that turns "whose laptop has the world?" into "whoever
is free presses START". Drive-backed lock, fencing and encrypted saves are the mechanism.

## Operating Context

- Hosting happens on a laptop at home or in a hostel, often behind a restrictive firewall
  (a FortiGate that allows outbound SSH and Tailscale but blocks the game port).
- Two hosting modes: **LAN** (same Wi-Fi) and **Internet** (Tailscale). The walkthrough belongs to
  the Internet mode, shown automatically the first time, replayable from a Settings tab.
- Real steps the walkthrough must cover: install Tailscale (publisher "Tailscale Inc." — a
  same-named PowerToys plugin exists and confuses people), sign in, BlockHost adds a Tailscale-only
  firewall rule (one admin prompt), share the host machine from the Tailscale admin console,
  friends install Tailscale and accept the share link, host presses START HOSTING and gives
  friends the `100.x.x.x` address that BlockHost displays.

## Capabilities and Constraints

- Navigation: Next, Back (Previous), Skip; first-run auto-open; replay from Settings.
- English only.
- Minecraft Java 26.3; the app already shows LAN and Tailscale addresses (v0.5.0).
- Must run offline-capable inside the packaged app: no CDN assets, fonts bundled locally
  (Press Start 2P and VT323, SIL Open Font License, already in `app/ui/fonts/`).
- **Copyright:** all art and sound must be original. No Mojang logos, textures, mobs, item art,
  UI sprites, or sound files. The word "Minecraft" may appear in plain text (nominative use).
  Sounds may evoke the feel of a block game (wooden clicks, block thunks, a level-up chime) but are
  synthesised in code, not sampled.
- The repository is public under MIT; nothing may be committed that we lack rights to.

## Brand Commitments

- Name: **BlockHost**. Existing identity: a blocky pixel world — grass-over-dirt top bar, stone
  slabs with bevelled edges, chunky bevelled buttons, Press Start 2P headings and VT323 body text,
  procedurally generated textures (see `app/ui/style.css`, `app/ui/app.js`). The user calls this
  "minecrafty" and wants the walkthrough to feel like the same world.
- Voice: plain, friendly, short sentences; "explain it like to a 5-year-old" without being babyish
  for teens.

## Evidence on Hand

- Real app UI to reference: `app/ui/index.html`, `app/ui/style.css`, screenshot
  `docs/screenshots/hosting.png`.
- Real setup facts: `docs/TAILSCALE.md` (branch `un_local_server`).
- No user testimonials, metrics or third-party artwork exist; none may be invented.

## Product Principles

1. The world is never at risk: every flow protects saves before convenience.
2. Friends install as little as possible and understand nothing technical.
3. Show the real thing: instructions point at what the user will actually see on screen.
4. Feels like part of the game world, never like corporate setup software.
5. Original or nothing: every asset is ours to publish.

## Accessibility & Inclusion

Readers are teens on laptops. Body text legible at a glance (no functional text under 11 px),
WCAG AA contrast, full keyboard use, and motion that respects the system reduced-motion setting.
