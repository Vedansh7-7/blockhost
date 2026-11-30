---
name: BlockHost
description: A shared-world launcher built as a small pixel world of dirt, grass, stone and gold.
colors:
  soil-900: "#1b140e"
  soil-700: "#3b2a1c"
  soil-500: "#6b4a2f"
  grass-700: "#2f5a1d"
  grass-500: "#4f8a2b"
  grass-300: "#86c24c"
  stone-800: "#2e2e30"
  stone-600: "#565659"
  stone-500: "#6e6e72"
  stone-300: "#a3a3a8"
  ember-600: "#8c2a1e"
  ember-400: "#d4553c"
  gold-400: "#e6b53a"
  gold-face: "#75520e"
  gold-shade: "#3f2c06"
  gold-light: "#fff1b8"
  ink: "#f2ead8"
  ink-dim: "#b8ad97"
  console: "#0f0b08"
  block-edge: "#000000"
  night-sky: "#17122a"
typography:
  display:
    fontFamily: "Pixel (Press Start 2P), monospace"
    fontSize: "18px"
    lineHeight: 1.15
    letterSpacing: "0"
  headline:
    fontFamily: "Pixel (Press Start 2P), monospace"
    fontSize: "clamp(16px, 1.6vw, 22px)"
    lineHeight: 1.45
    letterSpacing: "0"
  title:
    fontFamily: "Pixel (Press Start 2P), monospace"
    fontSize: "14px"
    lineHeight: 1.5
    letterSpacing: "0"
  body:
    fontFamily: "Term (VT323), monospace"
    fontSize: "20px"
    lineHeight: 1.15
  body-large:
    fontFamily: "Term (VT323), monospace"
    fontSize: "clamp(22px, 1.75vw, 28px)"
    lineHeight: 1.15
  data:
    fontFamily: "Term (VT323), monospace"
    fontSize: "34px"
    lineHeight: 1.15
  label:
    fontFamily: "Pixel (Press Start 2P), monospace"
    fontSize: "11px"
    lineHeight: 1
    letterSpacing: "0"
rounded:
  none: "0px"
spacing:
  px: "4px"
  xs: "6px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  panel-gap: "40px"
components:
  button-stone:
    backgroundColor: "{colors.stone-500}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "12px 14px 11px"
  button-go:
    backgroundColor: "{colors.grass-700}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "0 18px"
    height: "48px"
  button-gold:
    backgroundColor: "{colors.gold-face}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
  button-danger:
    backgroundColor: "{colors.ember-600}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
  tab:
    backgroundColor: "{colors.stone-800}"
    textColor: "{colors.ink-dim}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "12px 14px 10px"
    height: "44px"
  tab-active:
    backgroundColor: "{colors.gold-400}"
    textColor: "{colors.soil-900}"
  input:
    backgroundColor: "{colors.console}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "6px 8px"
  slab:
    backgroundColor: "{colors.stone-600}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "20px"
  console-well:
    backgroundColor: "{colors.console}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "12px"
  status-chip:
    backgroundColor: "{colors.console}"
    textColor: "{colors.grass-300}"
    rounded: "{rounded.none}"
    padding: "0 12px"
    height: "40px"
---

# Design System: BlockHost

## Overview

**Creative North Star: "The Block World Workbench"**

BlockHost is a small pixel world you operate a server from. Every surface is a material from that world: the window floor is procedural dirt, the top bar is a strip of grass laid over dirt, panels are bevelled stone slabs, readouts sit in dark console wells, and gold marks whatever is active or worth reading. Nothing is a flat corporate card; every block has a hard black edge and a lit top-left bevel.

The world is drawn, not borrowed. Dirt and stone textures are generated per launch from seeded noise in code, the logo cube is painted on a canvas, icons are authored on an 8-pixel grid, and the setup walkthrough's night terrain, house, camp, waypoint blocks and player are drawn pixel by pixel on a canvas scaled with nearest-neighbour rendering. Sound is synthesised (a wooden click, a block thunk, a footstep, a five-note chime); nothing is sampled. Density is moderate: big chunky controls, a 20 px terminal body face, and generous slab padding so a teen on a laptop reads it at a glance.

Motion is stepped, like a game: lamps blink in two steps, progress bars fill in eight steps, the pointer taps in three steps, step changes dissolve in 24 px chunks. Every animation has a still state under reduced motion.

**Key Characteristics:**
- Procedural dirt and stone textures as backgrounds (96 px tiles), never flat fills on structural surfaces.
- 4 px hard black edges on every block; square corners everywhere in the world.
- Inset bevels (light top-left, dark bottom-right) for raised material; the bevel inverts on press.
- Two bundled faces only: Press Start 2P for headings and controls, VT323 for reading.
- Gold means "active / look here"; grass green means "done / go / healthy"; ember means "danger / error".
- All art and sound original; the world evokes a block game without using any of its assets.

## Colors

An earthy, low-saturation material palette (soil, grass, stone) lit by one warm gold and one ember red, read in a warm off-white ink.

### Primary
- **Lantern Gold** (gold-400): the "look here" colour. Active tab face, focus outlines, the active waypoint dot, the walkthrough pointer and target outline, panel headings, inline code and highlighted words in walkthrough copy, the update bar.
- **Gold Face / Gold Shade** (gold-face, gold-shade): face and dark bevel of gold buttons, with gold-400 as their lit bevel. Used for one-off "do this now" actions (Open the gate).
- **Gold Light** (gold-light): sparkle highlights in drawn sprites and fire; never a UI fill.

### Secondary
- **Grass** (grass-300 / grass-500 / grass-700): healthy and done. grass-300 is the join address, ok console lines, the hosting lamp and status-chip success text; grass-500 is completed waypoint dots and progress stripes; grass-700 is the face of the walkthrough's Next button. The three together form the top bar's grass band (4 px light, 8 px mid, 4 px dark).

### Tertiary
- **Ember** (ember-600 / ember-400): danger and error. ember-600 is the Stop & Save button face; ember-400 is error text, error console lines and the error lamp.

### Neutral
- **Deep Soil** (soil-900): window floor under the dirt texture; dark text on gold.
- **Soil / Topsoil** (soil-700, soil-500): top bar dirt and sprite dirt.
- **Stone** (stone-800 / stone-600 / stone-500 / stone-300): stone-600 is slab and panel face; stone-500 is default button face and scrollbar thumb; stone-300 is the lit bevel; stone-800 is the shadow bevel, tab backs, footer bar, rule lines and the screen bezel.
- **Console** (console): the near-black well for inputs, logs, join boxes, progress tracks and status chips.
- **Block Edge** (block-edge): pure black, the 4 px outline on every block and the hard text shadow.
- **Ink / Dim Ink** (ink, ink-dim): body text and secondary labels. ink-dim reads only on console or soil, not on stone (see drift note in Do's and Don'ts).
- **Night Sky** (night-sky): base of the walkthrough's terrain strip; the canvas paints a five-band violet sky gradient over it.

### Named Rules
**The Gold Means Here Rule.** Gold marks exactly one thing per region: the active tab, the focused control, the current waypoint, the thing to click. If two things in one panel are gold, one of them is wrong.

**The Material, Not Fill Rule.** Structural surfaces (window floor, top bar, slabs, walkthrough panel) carry the procedural dirt or stone texture at 96 px. Flat colour is for wells (console), faces (buttons) and tiny marks.

## Typography

**Display Font:** Press Start 2P, bundled as "Pixel" (fallback monospace)
**Body Font:** VT323, bundled as "Term" (fallback monospace)

**Character:** a chunky 8-bit heading face that sounds like a game menu, paired with a narrow CRT terminal face that stays readable at length. Both are bundled locally (SIL OFL); no CDN.

### Hierarchy
- **Display** (Pixel, 18 px): the BLOCKHOST wordmark in the top bar, 3 px black text shadow.
- **Headline** (Pixel, clamp 16-22 px, line-height 1.45): walkthrough step titles, ink colour, 3 px black shadow, balanced wrap.
- **Title** (Pixel, 13-14 px, line-height 1.5): slab headings (gold) and the host state line ("YOU ARE HOSTING").
- **Body** (Term, 20 px, line-height 1.15): all reading text in the app; console lines at 19 px.
- **Body Large** (Term, clamp 22-28 px): walkthrough instructions, so a first-time reader never squints.
- **Data** (Term, 34 px): the join address, grass green, click to copy.
- **Label** (Pixel, 11-13 px): buttons and tabs, 2 px black text shadow.

### Named Rules
**The Two Faces Rule.** Pixel for things you press or scan; Term for things you read. No third face anywhere in the world. The only exception is inside a screen recreation (see Components).

**The Eleven Pixel Floor.** No functional text below 11 px. Pixel-face labels sit at 11 px or larger.

## Layout

The app is a column: optional gold update bar, the grass top bar, then one screen region with 16 px padding. The hosting screen is a two-column grid (360 px status slab, flexible console slab, 16 px gap) that collapses to one column under 860 px. Setup forms sit in a single centred slab up to 560 px; modals are up to 560 px (680 px wide variant) over an 78% soil-black scrim.

The walkthrough is a full-window three-row grid: a terrain strip of 38vh (minimum 150 px; 30vh when the window is under 640 px tall), the stone step panel, and a stone-800 footer. The panel is two columns (copy up to 540 px, screen up to 640 px, 40 px gap, centred) with side padding clamp(24px, 4vw, 56px), collapsing to one column under 760 px. The footer is a three-cell grid: Back left, progress dots with "Stop n of 7" and a quiet Skip in the middle, Next right.

Spacing works on the 4 px block unit: 4/6/8/12/16/20 px steps, 40 px only between the walkthrough's two columns.

## Elevation & Depth

Depth is material, not light. Raised things are bevelled with two inset 4 px shadows (light top-left, dark bottom-right) inside a 4 px black outline; pressed things invert the bevel. Wells (console, inputs) are recessed with a 2 px black inner shadow on input fields. There are no soft drop shadows in the world; the only glow is the green hosting lamp (0 0 18px grass-300), meaning "alive".

### Shadow Vocabulary
- **Raised bevel** (`box-shadow: inset 4px 4px 0 <hi>, inset -4px -4px 0 <lo>`): slabs, buttons, icon buttons; hi/lo come from the same material ramp as the face.
- **Pressed bevel** (hi and lo swapped, content nudged 1-2 px down-right): button active state.
- **Well** (`box-shadow: inset 2px 2px 0 #000`): input fields.
- **Pixel text shadow** (`text-shadow: 2px 2px 0 #000`, 3 px on display and headline): every Pixel-face label on a textured or coloured face. This hard offset is the world's native game-text treatment, not a decorative card shadow.
- **Alive glow** (`box-shadow: 0 0 18px grass-300`): the hosting lamp only.

### Named Rules
**The Bevel Not Blur Rule.** Height is shown with inset bevels and black edges. Blurred drop shadows exist only inside screen recreations, where they imitate the real OS.

## Shapes

Square everywhere in the world: 0 radius, 4 px black outlines (3 px on small marks such as progress dots and sky labels). Icons and the pointer are authored on a pixel grid and rendered with crisp edges; canvases use nearest-neighbour scaling. The only rounded corners in the product are inside screen recreations, copying the real software being depicted.

## Components

### Buttons
Chunky, bevelled blocks you can almost hear click.
- **Shape:** square, 4 px black outline, raised bevel from the face's material ramp.
- **Stone (default):** stone-500 face, stone-300 lit edge, stone-800 shadow edge, ink label with 2 px shadow, 11 px Pixel. Large variant 13 px with 16/18 px padding for primary hosting actions.
- **Go:** grass face. The walkthrough's Next uses grass-700 with grass-500 lit edge (ink reads at 6.7:1); the main app's green button uses grass-500.
- **Gold:** gold-face with gold-400 lit edge, for the one action a step asks for.
- **Danger:** ember-600 face, ember-400 lit edge, for Stop & Save.
- **Hover / Focus / Active / Disabled:** brightness 1.12-1.15 on hover; 4 px gold outline offset 2-3 px on focus-visible; bevel inverts and content shifts on press; grayscale and darkened when disabled. Walkthrough buttons are 48 px tall and may carry a 16 px pixel icon.
- **Quiet (Skip):** Term 20 px, underlined, no block, 44 px tall hit area.

### Tabs
Stone-800 blocks open at the bottom, sitting on a 4 px stone-800 rule; active tab turns into a gold face with soil-900 text and no shadow. 44 px minimum height.

### Cards / Containers (Slabs and Wells)
- **Slab:** stone-600 with stone texture, 4 px black edge, raised bevel, 20 px padding. Every main panel is a slab.
- **Well:** console black with 4 px black edge, 10-12 px padding. Holds the join address, logs, progress tracks and status chips.

### Inputs / Fields
Console-black wells, Term 22 px ink, 4 px black border, 2 px inner shadow; focus turns the border gold. Checkboxes take grass-500 accent. Selects match inputs.

### Status Lamp
A 36 px bevelled square: off (stone-800), idle (stone-300), hosting (grass-300 with glow), busy (gold, 1 s two-step blink), error (ember-400, 0.7 s blink). Blinks stop under reduced motion.

### Quest Map (walkthrough terrain strip)
A canvas world at 72 logical px tall, scaled pixelated: violet night sky with stars and a moon, distant hills, grass-topped dirt terrain, the player's house on the left and the friends' camp on the right, seven waypoint stones on the path. The current waypoint is gold-capped; finished waypoints rise out of the ground with dust and a thunk. The player walks between them and the camera follows; at the end the camp lantern lights. Sky labels ("Your house", "Friends' camp") are soil-900 tags with a 3 px black edge and a gold pixel arrow when the landmark is off-screen. A sound toggle sits top-right as a 44 px stone icon button.

### Screen Recreation
A stone-800 bezel (8 px padding, 4 px black edge) frames a simplified recreation of the real screen the user will see: browser page, Windows prompt, tray menu, chat, or BlockHost's own join box rebuilt from the app's real classes. Inside the bezel the recreation uses the depicted system's own type (Segoe UI / system sans), light greys, radii and soft shadows, so it reads as "that window", not as the world. The target gets a 3 px gold outline and a pixel pointer (36 px, gold with soil-900 outline) taps it in three steps. A Term caption sits below.

### Progress Dots
Seven 14 px squares with 3 px black edges: stone-500 pending, grass-500 done, gold-400 current, above "Stop n of 7".

## Do's and Don'ts

### Do:
- **Do** draw every sprite, icon, texture and sound in code or author it from scratch; keep all art and sound original and publishable under the repo's MIT licence.
- **Do** give the player sprite its own palette (gold hair, red jacket, grey trousers) and keep it distinct from the block game's default character.
- **Do** build new panels as textured stone slabs with 4 px black edges and inset bevels, and put readouts in console wells.
- **Do** use gold for the single active or target element, grass for done/go, ember for danger.
- **Do** keep Press Start 2P for headings and controls and VT323 for reading text, both from the bundled font files.
- **Do** use stepped animation (steps() timing, chunk dissolves, frame-counted canvas motion) and provide a still state under prefers-reduced-motion.
- **Do** show the real thing: a recreation of the exact screen with a gold outline and pixel pointer on the thing to click.
- **Do** keep controls at 44 px or taller and focus outlines at 4 px gold.

### Don't:
- **Don't** use Mojang assets of any kind: no logos, block textures, mobs, item art, UI sprites or sound files, and no Tailscale logo. Product names in plain text only.
- **Don't** sample sounds; synthesise them.
- **Don't** round corners or use blurred drop shadows anywhere in the world; those belong only inside a screen recreation.
- **Don't** load fonts or images from a CDN; the app must work offline from its bundle.
- **Don't** put a third typeface in the world outside screen recreations.
- **Don't** set functional text below 11 px or put ink-dim on stone faces (3.3:1); dim text belongs on console or soil.
