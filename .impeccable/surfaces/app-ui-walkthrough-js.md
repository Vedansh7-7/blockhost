---
version: 1
slug: "app-ui-walkthrough-js"
primary_target: "app/ui/walkthrough.js"
related_targets: ["app/ui/walkthrough.css"]
---

# Surface: Internet-hosting walkthrough

Scope: full-window first-run walkthrough for BlockHost's Internet (Tailscale) hosting mode; replayable from Settings. Visitor mode: Operate (finish a setup task).

Audience and job: teen gamer friends, fluent in the game, new to networking. Job: get Tailscale installed, signed in, shared, and hand friends the 100.x address, without asking anyone.

Content: seven real steps (welcome, install Tailscale from Tailscale Inc., sign in, BlockHost opens the Tailscale-only firewall, share this machine in the admin console, friends install + accept the link, START HOSTING and share the 100.x address). Controls: Next, Back, Skip; keyboard arrows and Esc.

Constraints: English only; original art and synthesised sound only (no Mojang assets, no Tailscale logo; names in plain text are fine); bundled fonts; WCAG AA; reduced motion honoured; no functional text under 11 px.

## Direction contract

THESIS: Setup is one journey across a pixel world, not a stack of slides. Seven waypoints on a path from your house to your friends' camp. It refuses the category default: a centred modal card with clip-art and a Next button.

OWN-WORLD: BlockHost's world, all of it: procedural dirt ground, grass-over-dirt terrain tiles, bevelled stone slabs, gold for the active waypoint, grass green for done, Press Start 2P headings, VT323 body at reading size, every arrow and icon pixel-drawn, wooden clicks and a block thunk synthesised in code.

STORY: You see where you are (your house), where you are going (the camp), and exactly what to click right now on a recognisable screen. Each finished step lifts a waypoint block out of the ground; at the end a lantern lights at the camp and your 100.x address is ready to share.

FIRST VIEWPORT: Top 38%: a wide terrain strip; house left, winding path with seven waypoint blocks, camp right, a small player walking between them. Bottom 62%: the step panel, title and one-sentence instruction plus the step's action button on the left, a pixel recreation of the real screen on the right with a pulsing gold pointer on the exact thing to click. Footer: Back left, Skip quiet in the middle, Next primary on the right.

FORM: Quest Map, position 4 of 7 on my ordered list; seed key 279da2fa. Signature interaction: on Next the player walks the path, the camera follows, the next waypoint block thunks up with dust, and the panel loads in as a pixel chunk dissolve.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
