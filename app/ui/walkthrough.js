/* Internet-hosting walkthrough for BlockHost.
   A full-window quest map: the player walks from their house to the friends' camp, one waypoint
   per setup step, while the panel below shows the real screen to click.
   All art is drawn here from scratch; all sound is synthesised. No external assets.

   Walkthrough.open({
     platform: "windows" | "mac",
     check: async () => ({ installed, loggedIn, ip, host, gate }),   // live setup status
     openDownload(), openAdmin(), openGate: async () => boolean,
     onClose(reason: "finish" | "skip" | "cancel")
   })
*/
(function () {
  "use strict";

  /* ================= pixel icons (authored, one 8-px grid) ================= */
  function pix(rows, colors) {
    const h = rows.length, w = rows[0].length;
    let r = "";
    rows.forEach((row, y) => [...row].forEach((ch, x) => {
      const c = colors[ch];
      if (c) r += `<rect x="${x}" y="${y}" width="1" height="1" fill="${c}"/>`;
    }));
    return `<svg viewBox="0 0 ${w} ${h}" shape-rendering="crispEdges" aria-hidden="true" focusable="false">${r}</svg>`;
  }
  const INK = { "#": "currentColor" };
  const ICON = {
    right: pix(["....#...", "....##..", "#######.", "########", "#######.", "....##..", "....#...", "........"], INK),
    left: pix(["...#....", "..##....", ".#######", "########", ".#######", "..##....", "...#....", "........"], INK),
    down: pix(["...##...", "...##...", "...##...", ".######.", "..####..", "...##...", "........", "########"], INK),
    shield: pix([".######.", "########", "###..###", "##....##", ".#....#.", ".##..##.", "..####..", "...##..."], INK),
    link: pix(["........", ".###....", "#...#...", "#..####.", "#...#..#", ".####..#", "....#..#", ".....##."], INK),
    check: pix(["........", ".......#", "......##", "#....##.", "##..##..", ".####...", "..##....", "........"], INK),
    wait: pix(["########", ".#....#.", "..#..#..", "...##...", "...##...", "..#..#..", ".#....#.", "########"], INK),
    soundOn: pix(["...#....", "..##..#.", "####.#..", "####.#.#", "####.#.#", "####.#..", "..##..#.", "...#...."], INK),
    soundOff: pix(["...#....", "..##....", "####.#.#", "####..#.", "####..#.", "####.#.#", "..##....", "...#...."], INK),
    net: pix(["##....##", "##....##", "..#..#..", "...##...", "...##...", "..#..#..", "##....##", "##....##"], INK),
  };
  const POINTER = pix([
    "#.........", "##........", "#o#.......", "#oo#......", "#ooo#.....", "#oooo#....",
    "#ooooo#...", "#oooooo#..", "#oooo####.", "#o##o#....", "##..#oo#..", ".....##...",
  ], { "#": "#1b140e", "o": "#e6b53a" });

  /* ================= sound: original synth, nothing sampled ================= */
  const Snd = {
    on: (() => { try { return localStorage.getItem("bh_wt_sound") !== "off"; } catch (e) { return true; } })(),
    ctx: null,
    ac() {
      if (!this.on) return null;
      if (!this.ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; this.ctx = new C(); }
      if (this.ctx.state === "suspended") this.ctx.resume();
      return this.ctx;
    },
    noise(dur, freq, q, gain, delay = 0) {
      const a = this.ac(); if (!a) return;
      const t = a.currentTime + delay, len = Math.max(1, Math.floor(a.sampleRate * dur));
      const buf = a.createBuffer(1, len, a.sampleRate), d = buf.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len);
      const src = a.createBufferSource(); src.buffer = buf;
      const f = a.createBiquadFilter(); f.type = "bandpass"; f.frequency.value = freq; f.Q.value = q;
      const g = a.createGain(); g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
      src.connect(f).connect(g).connect(a.destination); src.start(t);
    },
    tone(f1, f2, dur, type, gain, delay = 0) {
      const a = this.ac(); if (!a) return;
      const t = a.currentTime + delay, o = a.createOscillator(), g = a.createGain();
      o.type = type; o.frequency.setValueAtTime(f1, t); o.frequency.exponentialRampToValueAtTime(f2, t + dur);
      g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
      o.connect(g).connect(a.destination); o.start(t); o.stop(t + dur + 0.02);
    },
    click() { this.noise(0.04, 1900, 2.5, 0.35); this.tone(620, 420, 0.035, "triangle", 0.08); },   // wooden button
    thunk() { this.noise(0.1, 260, 1.1, 0.55); this.tone(150, 62, 0.14, "triangle", 0.4); },        // block lands
    step() { this.noise(0.035, 700, 0.9, 0.09); },                                                   // footstep on grass
    chime() { [523.25, 659.25, 783.99, 1046.5, 1318.5].forEach((f, i) => this.tone(f, f * 1.003, 0.22, "square", 0.05, i * 0.085)); },
  };

  /* ================= the world strip ================= */
  const H = 72, COL = 8;
  const WP_X = [84, 176, 268, 360, 452, 544, 636];
  const C = {
    grassL: "#86c24c", grass: "#4f8a2b", dirt: "#6b4a2f", dirtD: "#5a3d26", dirtL: "#7a5636",
    stone: "#6e6e72", stoneL: "#a3a3a8", stoneD: "#2e2e30", gold: "#e6b53a", goldL: "#fff1b8",
    plank: "#8b5e34", plankD: "#714a28", roof: "#4a2f1e", roofL: "#5f3c25",
  };
  const hash = (x, y) => (((x * 73856093) ^ (y * 19349663)) >>> 0);

  class World {
    constructor(host) {
      this.host = host;
      this.cv = document.createElement("canvas");
      this.cv.setAttribute("aria-hidden", "true");
      host.prepend(this.cv);
      this.g = this.cv.getContext("2d");
      this.labels = [this.label("Your house"), this.label("Friends' camp")];
      this.reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
      this.step = 0; this.finished = false;
      this.px = 46; this.target = this.px; this.facing = 1; this.walkT = 0; this.stepT = 0;
      this.cam = 0; this.rise = WP_X.map(() => 0); this.dust = [];
      this.buildTerrain(900);
      this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(host);
      this.resize();
    }
    label(text) {
      const el = document.createElement("div");
      el.innerHTML = `<span class="wt-arw l">${ICON.left}</span><span>${text}</span><span class="wt-arw r">${ICON.right}</span>`;
      el.className = "wt-landmark";
      el.setAttribute("aria-hidden", "true");
      this.host.appendChild(el); return el;
    }
    buildTerrain(width) {
      this.WW = width; this.cols = [];
      for (let c = 0; c * COL < width + COL; c++) {
        let h = 50 + Math.round(3.5 * Math.sin(c * 0.37) + 2.5 * Math.sin(c * 0.13 + 1.2));
        if (c <= 7) h = 50;                                // the house sits on flat ground
        if (c * COL >= 642 && c * COL <= 716) h = 50;      // so does the camp
        WP_X.forEach((x) => { if (Math.abs(c * COL + 4 - x) < 9) h = Math.min(h, 52); });
        this.cols.push(Math.max(44, Math.min(56, h)));
      }
    }
    surf(x) { return this.cols[Math.max(0, Math.min(this.cols.length - 1, Math.floor(x / COL)))]; }
    resize() {
      const r = this.host.getBoundingClientRect();
      this.S = Math.max(2, Math.floor(r.height / H));
      this.VW = Math.ceil(r.width / this.S);
      if (this.VW + 16 > this.WW) this.buildTerrain(this.VW + 16);
      this.cv.width = this.VW; this.cv.height = H;
      Object.assign(this.cv.style, { width: this.VW * this.S + "px", height: H * this.S + "px", top: "auto", bottom: "0" });
      this.draw(performance.now());
    }
    goTo(step, finished) {
      this.step = step; this.finished = !!finished;
      this.target = finished ? 690 : WP_X[step] - 11;
      if (this.reduced) { this.px = this.target; this.arrive(); }
    }
    arrive() {
      const i = this.step;
      if (this.rise[i] === 0) {
        this.rise[i] = this.reduced ? 1 : 0.001;
        Snd.thunk();
        if (!this.reduced) for (let k = 0; k < 14; k++)
          this.dust.push({ x: WP_X[i] + 3, y: this.surf(WP_X[i]) - 2, vx: (Math.random() - 0.5) * 44, vy: -Math.random() * 34 - 10, life: 0.55 + Math.random() * 0.35 });
      }
      for (let k = 0; k < i; k++) if (this.rise[k] === 0) this.rise[k] = 1;
    }
    update(dt) {
      const d = this.target - this.px;
      if (Math.abs(d) > 0.5) {
        this.facing = Math.sign(d);
        this.px += Math.sign(d) * Math.min(Math.abs(d), 58 * dt);
        this.walkT += dt; this.stepT += dt;
        if (this.stepT > 0.28) { this.stepT = 0; Snd.step(); }
        if (Math.abs(this.target - this.px) <= 0.5) { this.px = this.target; if (!this.finished) this.arrive(); }
      } else this.walkT = 0;
      this.rise = this.rise.map((r) => (r > 0 && r < 1 ? Math.min(1, r + dt * 3.2) : r));
      this.dust = this.dust.filter((p) => (p.life -= dt) > 0);
      this.dust.forEach((p) => { p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 60 * dt; });
      const camT = Math.max(0, Math.min(this.WW - this.VW, this.px - this.VW * 0.42));
      this.cam += (camT - this.cam) * Math.min(1, dt * (this.reduced ? 99 : 3.5));
    }
    draw(now) {
      const g = this.g, VW = this.VW, cam = Math.round(this.cam), tb = Math.floor(now / 400);
      const R = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
      // sky in bands
      [["#120e22", 0], ["#17122a", 14], ["#1d1632", 26], ["#251b3d", 36], ["#2c2045", 44]].forEach(([c, y]) => R(0, y, VW, H - y, c));
      // stars and moon (far parallax)
      for (let i = 0; i < 70; i++) {
        const sx = (hash(i, 7) % (this.WW)) - cam * 0.12, sy = 2 + hash(i, 13) % 30;
        if (sx < 0 || sx >= VW) continue;
        const tw = this.reduced ? 1 : (hash(i, tb) % 9 === 0 ? 0 : 1);
        if (tw) R(Math.round(sx), sy, 1, 1, i % 5 ? "#8f86b8" : "#f2ead8");
      }
      const mx = Math.round(VW * 0.78 - cam * 0.04);
      R(mx + 1, 6, 6, 8, "#efe6c8"); R(mx, 7, 8, 6, "#efe6c8"); R(mx + 2, 8, 2, 2, "#d8cfb0"); R(mx + 5, 10, 1, 1, "#d8cfb0");
      // far hills
      for (let x = 0; x < VW; x += 2) {
        const hx = x + cam * 0.45, q = Math.floor(hx / 4);
        const h = 38 + Math.round(5 * Math.sin(q * 0.21) + 3 * Math.sin(q * 0.47 + 2));
        R(x, h, 2, H - h, "#1a2618"); R(x, h, 2, 1, "#24341f");
      }
      // blocky ground
      for (let c = Math.floor(cam / COL); c * COL < cam + VW + COL; c++) {
        const top = this.cols[c] ?? 50, x = c * COL - cam;
        for (let y = top; y < H; y += 2) for (let xx = 0; xx < COL; xx += 2) {
          const n = hash(c * COL + xx, y) % 11;
          R(x + xx, y, 2, 2, n < 2 ? C.dirtD : n > 8 ? C.dirtL : C.dirt);
        }
        R(x, top, COL, 1, C.grassL); R(x, top + 1, COL, 1, C.grass);
        if (c * COL >= 56 && c * COL < 648) {                           // the trodden path
          for (let xx = 0; xx < COL; xx++) {
            const tuft = hash(c * COL + xx, 9) % 7 === 0;
            R(x + xx, top, 1, 1, tuft ? C.grassL : "#c2a271");
            R(x + xx, top + 1, 1, 1, tuft ? C.grass : "#9c7d52");
          }
        }
        if (hash(c, 3) % 3 === 0) R(x + (hash(c, 5) % 6), top + 2, 1, 1, C.grass);
        const left = this.cols[c - 1] ?? top;
        if (left > top) { R(x, top, 1, left - top, "#3d6b22"); }      // lit edge where a step rises
      }
      this.drawHouse(R, 16 - cam, 50, tb);
      this.drawCamp(R, 642 - cam, 50, now);
      WP_X.forEach((wx, i) => this.drawWaypoint(R, wx - cam, this.surf(wx), i, now));
      this.drawPlayer(R, Math.round(this.px) - cam, this.surf(this.px));
      this.dust.forEach((p) => R(Math.round(p.x) - cam, Math.round(p.y), 2, 2, p.life > 0.3 ? "#b39a7a" : "#7d6b55"));
      // floating labels track the house and the camp
      const W = this.host.clientWidth, canvasTop = this.host.clientHeight - H * this.S;
      const place = (el, wx, topY) => {
        const sx = (wx - cam) * this.S, w = el.offsetWidth, h = el.offsetHeight;
        const off = sx < 0 ? "l" : sx > W ? "r" : "";
        el.dataset.off = off;
        let lx = off === "l" ? 10 : off === "r" ? W - w - 10 : Math.round(sx - w / 2);
        lx = Math.max(10, Math.min(W - w - 10, lx));
        let ty = Math.round(canvasTop + topY * this.S - h - 6);
        if (lx + w > W - 70 && ty < 62) ty = 62;                              // keep clear of the sound button
        el.style.transform = `translate(${lx}px, ${Math.max(8, ty)}px)`;
      };
      place(this.labels[0], 34, 22); place(this.labels[1], 681, 30);
    }
    drawHouse(R, x, gy, tb) {
      R(x + 24, 20, 5, 9, "#5a5a5e"); R(x + 24, 20, 5, 1, "#7a7a7e");                         // chimney
      if (!this.reduced) for (let k = 0; k < 3; k++) {                                         // smoke
        const sy = 18 - ((tb + k * 2) % 6) * 2;
        R(x + 25 + (k % 2), sy, 2 + (k % 2), 2, k % 2 ? "#4a4458" : "#5a536b");
      }
      for (let y = gy - 17; y < gy; y++) R(x + 2, y, 30, 1, (y % 3) ? C.plank : C.plankD);        // plank walls
      R(x + 2, gy - 17, 1, 17, C.plankD); R(x + 31, gy - 17, 1, 17, "#5a3a1f");
      for (let s = 0; s < 6; s++) R(x - 1 + s * 2, gy - 18 - s * 2, 38 - s * 4, 2, s % 2 ? C.roof : C.roofL); // stepped roof
      R(x + 6, gy - 12, 8, 7, "#3a2412"); R(x + 7, gy - 11, 6, 5, "#e6b53a");                    // warm window
      R(x + 9, gy - 11, 1, 5, "#3a2412"); R(x + 7, gy - 9, 6, 1, "#3a2412");
      R(x + 19, gy - 10, 7, 10, "#4a2f1e"); R(x + 24, gy - 5, 1, 1, C.gold);                     // door
    }
    drawCamp(R, x, gy, now) {
      for (let s = 0; s < 14; s++) R(x + 16 - s, gy - 14 + s, 4 + s * 2, 1, s % 3 ? "#b8a070" : "#cdb688"); // tent
      R(x + 17, gy - 7, 4, 7, "#2a1f14");
      R(x + 1, gy - 2, 9, 2, "#5c3a24"); R(x + 3, gy - 3, 5, 1, "#4a2f1e");                       // fire logs
      const lit = this.finished;
      if (lit && !this.reduced) {
        const f = Math.floor(now / 120) % 3;
        R(x + 4, gy - 5 - f, 3, 3 + f, "#d4553c"); R(x + 5, gy - 4 - f, 1, 2, C.goldL); R(x + 3 + f, gy - 7 - f, 1, 1, C.gold);
      }
      R(x + 40, gy - 15, 2, 15, "#6b4a2f");                                                      // lantern post
      R(x + 37, gy - 20, 8, 1, "#3a3a3e"); R(x + 38, gy - 19, 6, 6, lit ? "#ffd76a" : "#2b2a33");
      R(x + 37, gy - 19, 1, 6, "#3a3a3e"); R(x + 44, gy - 19, 1, 6, "#3a3a3e"); R(x + 37, gy - 13, 8, 1, "#3a3a3e");
      if (lit) {
        const p = this.reduced ? 0 : Math.floor(now / 300) % 2;
        R(x + 35 - p, gy - 17, 1, 1, C.goldL); R(x + 46 + p, gy - 17, 1, 1, C.goldL); R(x + 41, gy - 23 - p, 1, 1, C.goldL);
        for (let i = 0; i < 7; i++) {                                                            // fireflies
          const t = now / 900 + i * 1.7;
          const fx = x + 20 + Math.round(Math.sin(t) * 26), fy = gy - 18 + Math.round(Math.cos(t * 1.3) * 8);
          if (this.reduced || hash(i, Math.floor(now / 250)) % 3) R(fx, fy, 1, 1, C.gold);
        }
      }
    }
    drawWaypoint(R, x, gy, i, now) {
      const done = i < this.step || this.finished, active = i === this.step && !this.finished;
      if (!active && !done) {                                                  // an empty stone socket
        R(x - 1, gy - 2, 10, 2, "#8a8a8e"); R(x - 1, gy - 2, 10, 1, "#a3a3a8"); R(x + 1, gy - 2, 6, 1, "#1b140e");
        return;
      }
      const r = this.rise[i] || 0, u = r - 1;
      const ease = r >= 1 ? 1 : 1 + 2.7 * u * u * u + 1.7 * u * u;              // overshoot, then settle
      const h = Math.max(3, Math.round(3 + 10 * ease));
      const top = gy - h;
      R(x, top, 8, h, C.stone); R(x, top, 1, h, C.stoneL); R(x + 7, top, 1, h, C.stoneD);
      R(x + 2, top + 4, 2, 1, "#5f5f63"); R(x + 4, top + 8, 3, 1, "#5f5f63");
      if (active) {
        R(x, top, 8, 2, C.gold);
      } else {                                                                 // a lamp: light spreads as you go
        R(x, top, 8, 1, C.stoneL);
        R(x + 3, top - 6, 2, 6, "#3a2a1c");
        R(x + 2, top - 10, 4, 4, "#ffd76a"); R(x + 2, top - 10, 4, 1, "#3a3a3e"); R(x + 3, top - 9, 2, 2, C.goldL);
        R(x, top - 9, 1, 2, "rgba(255,215,106,.55)"); R(x + 7, top - 9, 1, 2, "rgba(255,215,106,.55)");
        R(x - 2, gy, 12, 1, "rgba(255,215,106,.35)");
      }
    }
    drawPlayer(R, x, gy) {
      const walking = this.walkT > 0 && !this.reduced, f = walking ? Math.floor(this.walkT / 0.14) % 2 : 0;
      const rows = ["..ccc..", ".cccccC", ".rssss.", ".rsses.", "..ssss.", "pjjjjj.", "pjjjjjs", "pjjjjj.",
        "..gggg.", f ? "...gg.." : "..g..g.", f ? "...gg.." : "..g..g.", f ? "...nn.." : ".nn.nn."];
      const col = { c: "#e6b53a", C: "#a37a16", r: "#8a3b1c", s: "#c98e5c", e: "#1b140e",
        j: "#c2482f", p: "#6b4a2f", g: "#4a4a52", n: "#2a1f14" };
      const bob = walking && f ? 1 : 0;
      rows.forEach((row, y) => [...row].forEach((ch, xx) => {
        if (col[ch]) R(x - 3 + (this.facing > 0 ? xx : 6 - xx), gy - 12 + y + bob, 1, 1, col[ch]);
      }));
    }
    destroy() { this.ro.disconnect(); }
  }

  /* ================= the seven stops ================= */
  function steps(env, info) {
    const win = env.platform !== "mac";
    const host = esc(info.host || "this computer"), ip = esc(info.ip || "100.x.x.x");
    const status = (ok, yes, no) => ({ ok, text: ok ? yes : no });
    return [
      {
        title: "Play with friends anywhere",
        body: `<p>Friends who aren't on your Wi-Fi can still join. You'll build a private road to them with a free app called <b>Tailscale</b>.</p>
               <p class="wt-note">Seven stops, about a minute each. Press Next when you're ready.</p>`,
        caption: "Where friends' address appears in BlockHost.",
        screen: `<div class="scr bh"><div class="join-box"><div class="label">JOIN ADDRESS</div>
                   <div class="sublabel">Same Wi-Fi (LAN)</div><div class="ip">192.168.1.23</div>
                   <div class="sublabel">Internet (Tailscale)</div><div class="ip tgt" data-tgt>${ip}</div></div>
                 <div class="hint">Minecraft &gt; Multiplayer &gt; Add Server.</div></div>`,
        alt: "BlockHost's join address box, with the Internet address highlighted.",
      },
      {
        title: "Get Tailscale",
        body: `<p>Download Tailscale and install it like any other app.</p>
               <p class="wt-note">Pick the one made by <b>Tailscale Inc.</b> Not "Tailscale Command Palette": that's a different thing.</p>`,
        action: { label: "Open download page", icon: "down", run: () => env.openDownload() },
        status: status(info.installed, "Tailscale is installed.", "Waiting for Tailscale to be installed..."),
        caption: "Simplified picture of the download page.",
        screen: `<div class="scr"><div class="scr-bar"><span class="scr-url">tailscale.com/download</span></div>
                 <div class="scr-body"><h4>Download Tailscale</h4><div class="muted">Free for personal use</div>
                 <span class="fake-btn tgt" data-tgt>Download Tailscale for ${win ? "Windows" : "macOS"}</span>
                 <div class="muted" style="margin-top:22px">Publisher: Tailscale Inc.</div></div></div>`,
        alt: "The Tailscale download page with the download button highlighted.",
      },
      {
        title: "Sign in once",
        body: win
          ? `<p>Find the Tailscale icon in the taskbar, bottom-right near the clock. It may hide under the <b>^</b> arrow.</p><p>Click it and choose <b>Log in</b>. Google, Microsoft or GitHub all work.</p>`
          : `<p>Find the Tailscale icon in the menu bar, top-right.</p><p>Click it and choose <b>Log in</b>. Google, Microsoft or GitHub all work.</p>`,
        status: status(info.loggedIn, `Signed in. Your Internet address is ${ip}.`, "Waiting for you to sign in..."),
        caption: "Simplified picture of the Tailscale menu.",
        screen: win
          ? `<div class="scr dark"><div class="popup"><div class="tgt" data-tgt>Log in...</div><div>Preferences</div><div>Exit</div></div>
             <div class="tray"><span>^</span><span class="ico">${ICON.net}</span><span>12:41</span></div></div>`
          : `<div class="scr dark"><div class="tray" style="top:0;bottom:auto"><span class="ico">${ICON.net}</span><span>12:41</span></div>
             <div class="popup" style="top:46px;bottom:auto;right:24px"><div class="tgt" data-tgt>Log in...</div><div>Preferences</div><div>Quit</div></div></div>`,
        alt: "The Tailscale menu with Log in highlighted.",
      },
      win ? {
        title: "Open the gate",
        body: `<p>BlockHost will ask Windows to let friends in <b>through Tailscale only</b>. Nobody else on the internet can get in.</p>
               <p>Press the button, then choose <b>Yes</b> on the pop-up.</p>`,
        action: { label: "Open the gate", icon: "shield", run: () => env.openGate() },
        status: status(info.gate, "The gate is open for Tailscale friends.", "The gate isn't open yet."),
        caption: "Simplified Windows permission pop-up.",
        screen: `<div class="scr"><div class="uac"><div class="muted">User Account Control</div>
                 <h4 style="font-size:17px;margin:6px 0">Do you want to allow this app to make changes to your device?</h4>
                 <div><b>Network Command Shell</b></div><div class="muted">Verified publisher: Microsoft Windows</div>
                 <div class="btns"><span class="yes tgt" data-tgt>Yes</span><span>No</span></div></div></div>`,
        alt: "A Windows permission pop-up with the Yes button highlighted.",
      } : {
        title: "Open the gate",
        body: `<p>Nothing to press on a Mac. The first time you host, macOS asks once whether Java may accept connections.</p>
               <p>Choose <b>Allow</b>.</p>`,
        status: status(true, "Nothing to do here on a Mac.", ""),
        caption: "Simplified macOS pop-up, shown when you first host.",
        screen: `<div class="scr"><div class="uac" style="--uac-bar:#6b6f78"><h4 style="font-size:17px;margin:0 0 6px">Do you want the application "java" to accept incoming network connections?</h4>
                 <div class="btns"><span>Deny</span><span class="yes tgt" data-tgt>Allow</span></div></div></div>`,
        alt: "A macOS pop-up with the Allow button highlighted.",
      },
      {
        title: "Share your computer",
        body: `<p>Open Tailscale's sharing page. Find <b>${host}</b>, click the <b>...</b> on its row, then <b>Share</b>.</p>
               <p class="wt-note">Copy the link it makes. Only this one computer is shared, nothing else of yours.</p>`,
        action: { label: "Open sharing page", icon: "link", run: () => env.openAdmin() },
        caption: "Simplified. Yours lists your own devices.",
        screen: `<div class="scr" style="min-height:224px"><div class="scr-bar"><span class="scr-url">login.tailscale.com/admin/machines</span></div>
                 <div class="scr-body" style="padding:12px 0 0"><h4 style="padding:0 14px">Machines</h4>
                 <div class="row mine"><span class="name">${host}</span><span class="addr">${ip}</span><span>...</span></div>
                 <div class="row"><span class="name muted">phone</span><span class="addr muted">100.x.x.x</span><span class="muted">...</span></div>
                 <div class="menu" style="right:18px;top:118px"><div>Edit machine name</div><div class="hl tgt" data-tgt>Share...</div></div></div></div>`,
        alt: `The Tailscale machines page with this computer's Share option highlighted.`,
      },
      {
        title: "Invite your friends",
        body: `<p>Send the link to each friend. They install Tailscale, sign in with <b>their own</b> account, and open your link.</p>
               <p class="wt-note">One link per friend. They can only ever see this computer.</p>`,
        caption: "An example chat. Your link will be different.",
        screen: `<div class="scr"><div class="chat">
                 <div class="bubble me">Join my world! Install Tailscale, then open this: <a class="tgt" data-tgt style="display:inline-block;white-space:nowrap">tailscale.com/invite/a1b2c3</a></div>
                 <div class="bubble">Done, I accepted it.</div>
                 <div class="bubble me">Nice. I'll start hosting.</div></div></div>`,
        alt: "An example chat sending the share link to a friend.",
      },
      {
        title: "Start the game",
        body: `<p>Press <b>START HOSTING</b> in BlockHost, then give friends your Internet address:</p>
               <p style="font-size:36px;color:var(--grass-300)">${ip}</p>
               <p class="wt-note">They add it in Minecraft: Multiplayer &gt; Add Server.</p>`,
        caption: "BlockHost, ready to host.",
        screen: `<div class="scr bh"><div class="join-box"><div class="label">JOIN ADDRESS</div>
                   <div class="sublabel">Internet (Tailscale)</div><div class="ip">${ip}</div></div>
                 <span class="btn btn-green big tgt" data-tgt style="display:inline-block">START HOSTING</span></div>`,
        alt: "BlockHost with the Start Hosting button highlighted.",
      },
    ];
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }

  /* ================= controller ================= */
  function open(env) {
    env = Object.assign({ platform: "windows", check: async () => ({}), openDownload() {}, openAdmin() {},
      openGate: async () => false, onClose() {} }, env || {});
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const root = document.createElement("div");
    root.className = "wt";
    root.setAttribute("role", "dialog"); root.setAttribute("aria-modal", "true"); root.setAttribute("aria-labelledby", "wt-title");
    root.innerHTML = `
      <div class="wt-world"><div class="wt-hud">
        <button class="wt-icon-btn" id="wt-sound" type="button"></button></div></div>
      <section class="wt-panel"><div class="wt-copy"></div><figure class="wt-screen" style="margin:0"></figure></section>
      <footer class="wt-foot">
        <div class="left"><button class="wt-btn" id="wt-back" type="button">${ICON.left}Back</button></div>
        <div class="wt-progress"><div class="wt-dots"></div>
          <div class="wt-meta"><span class="wt-count"></span><button class="wt-skip" id="wt-skip" type="button">Skip setup</button></div></div>
        <div class="right"><button class="wt-btn go" id="wt-next" type="button">Next${ICON.right}</button></div>
      </footer>
      <div class="wt-sr" aria-live="polite"></div>`;
    document.body.appendChild(root);
    const $ = (s) => root.querySelector(s);
    const world = new World($(".wt-world"));
    const lastFocus = document.activeElement;
    let i = 0, info = {}, poll = null, raf = 0, last = performance.now(), closed = false;

    const soundBtn = $("#wt-sound");
    const paintSound = () => {
      soundBtn.innerHTML = Snd.on ? ICON.soundOn : ICON.soundOff;
      soundBtn.setAttribute("aria-label", Snd.on ? "Sound on" : "Sound off");
      soundBtn.setAttribute("aria-pressed", String(Snd.on));
      soundBtn.style.color = "#f2ead8";
    };
    soundBtn.onclick = () => {
      Snd.on = !Snd.on; try { localStorage.setItem("bh_wt_sound", Snd.on ? "on" : "off"); } catch (e) { /* storage off */ }
      paintSound(); Snd.click();
    };
    paintSound();

    function dissolve() {
      if (reduced) return;
      root.querySelectorAll(".wt-dissolve").forEach((c) => c.remove());     // never stack overlays
      const panel = $(".wt-panel"), r = panel.getBoundingClientRect(), B = 24;
      const cv = document.createElement("canvas"); cv.className = "wt-dissolve";
      const cw = Math.ceil(r.width / B), ch = Math.ceil(r.height / B);
      cv.width = cw; cv.height = ch; cv.style.top = panel.scrollTop + "px";
      panel.appendChild(cv);
      const g = cv.getContext("2d"), cells = [];
      for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) cells.push([x, y]);
      cells.sort(() => Math.random() - 0.5);
      cells.forEach(([x, y]) => { g.fillStyle = (x + y) % 3 ? "#565659" : "#4f4f53"; g.fillRect(x, y, 1, 1); });
      // counted in frames (about 16 at 60 Hz) so a slow or throttled clock can't strand it
      let frame = 0;
      const FRAMES = 16;
      (function tick() {
        if (!cv.isConnected) return;
        frame++;
        const k = Math.min(1, frame / FRAMES), n = Math.floor(cells.length * (1 - Math.pow(1 - k, 3)));
        for (let j = 0; j < n; j++) g.clearRect(cells[j][0], cells[j][1], 1, 1);
        if (k < 1) requestAnimationFrame(tick); else cv.remove();
      })();
      setTimeout(() => cv.remove(), 700);                                   // safety net
    }

    function placePointer() {
      const scr = $(".wt-screen"), t = scr.querySelector("[data-tgt]");
      let p = scr.querySelector(".wt-pointer");
      if (!t) { if (p) p.remove(); return; }
      if (!p) { p = document.createElement("div"); p.className = "wt-pointer"; p.innerHTML = POINTER; p.setAttribute("aria-hidden", "true"); scr.appendChild(p); }
      const a = scr.getBoundingClientRect(), b = t.getBoundingClientRect();
      p.style.left = Math.round(b.right - a.left - 10) + "px";
      p.style.top = Math.round(b.bottom - a.top - 8) + "px";
    }

    function renderStatus() {
      const s = steps(env, info)[i], box = $(".wt-status");
      if (!box || !s.status) return;
      box.className = "wt-status " + (s.status.ok ? "ok" : "wait");
      box.innerHTML = (s.status.ok ? ICON.check : ICON.wait) + `<span>${s.status.text}</span>`;
    }

    function render(focus) {
      const all = steps(env, info), s = all[i];
      $(".wt-copy").innerHTML = `<h2 id="wt-title" tabindex="-1">${s.title}</h2>${s.body}
        <div class="wt-action">${s.action ? `<button class="wt-btn gold" id="wt-act" type="button">${ICON[s.action.icon]}${s.action.label}</button>` : ""}
        ${s.status ? `<div class="wt-status" role="status"></div>` : ""}</div>`;
      $(".wt-screen").innerHTML = `<div class="wt-bezel" role="img" aria-label="${esc(s.alt)}">${s.screen}</div>
        <figcaption class="wt-cap">${s.caption}</figcaption>`;
      if (s.action) $("#wt-act").onclick = async () => {
        Snd.click();
        const r = s.action.run();
        if (r && r.then) { await r; refresh(); }
      };
      renderStatus();
      $(".wt-dots").innerHTML = all.map((_, k) => `<i class="${k < i ? "done" : k === i ? "on" : ""}"></i>`).join("");
      $(".wt-count").textContent = `Stop ${i + 1} of ${all.length}`;
      $("#wt-back").style.visibility = i === 0 ? "hidden" : "visible";
      $("#wt-skip").style.visibility = i === all.length - 1 ? "hidden" : "visible";
      $("#wt-next").innerHTML = i === all.length - 1 ? `Finish${ICON.check}` : `Next${ICON.right}`;
      $(".wt-sr").textContent = `Stop ${i + 1} of ${all.length}: ${s.title}`;
      requestAnimationFrame(placePointer);
      if (focus) $("#wt-title").focus();
      clearInterval(poll);
      if (s.status && !s.status.ok) poll = setInterval(refresh, 2500);
    }

    async function refresh() {
      try { info = Object.assign({}, info, await env.check()); } catch (e) { /* offline or not installed */ }
      if (closed) return;
      const s = steps(env, info)[i];
      renderStatus();
      if (s.status && s.status.ok) clearInterval(poll);
    }

    function go(n) {
      if (n < 0 || n >= 7 || n === i) return;
      Snd.click(); i = n; dissolve(); render(true); world.goTo(i, false);
    }
    function finish() {
      Snd.click(); world.goTo(6, true); Snd.chime();
      $("#wt-next").disabled = true;
      $(".wt-sr").textContent = "Setup finished. Your friends' lantern is lit.";
      setTimeout(() => close("finish"), reduced ? 400 : 2600);
    }
    function close(reason) {
      if (closed) return;
      closed = true; clearInterval(poll); cancelAnimationFrame(raf); world.destroy();
      document.removeEventListener("keydown", onKey, true);
      root.remove();
      if (lastFocus && lastFocus.focus) lastFocus.focus();
      env.onClose(reason);
    }
    function onKey(e) {
      const typing = e.target && e.target.closest && e.target.closest("input,textarea");
      if (e.key === "Escape") { e.preventDefault(); close("cancel"); }
      else if (e.key === "ArrowRight" && !typing) { e.preventDefault(); i === 6 ? finish() : go(i + 1); }
      else if (e.key === "ArrowLeft" && !typing) { e.preventDefault(); go(i - 1); }
      else if (e.key === "Tab") {                                                              // keep focus inside
        const f = [...root.querySelectorAll("button:not([disabled]), [href], [tabindex='-1']#wt-title")]
          .filter((el) => el.offsetParent !== null && el.style.visibility !== "hidden");
        const first = f[0], lastEl = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); lastEl.focus(); }
        else if (!e.shiftKey && document.activeElement === lastEl) { e.preventDefault(); first.focus(); }
      }
    }
    $("#wt-next").onclick = () => (i === 6 ? finish() : go(i + 1));
    $("#wt-back").onclick = () => go(i - 1);
    $("#wt-skip").onclick = () => close("skip");
    document.addEventListener("keydown", onKey, true);
    addEventListener("resize", () => requestAnimationFrame(placePointer));

    (function loop(now) {
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      world.update(dt); world.draw(now);
      raf = requestAnimationFrame(loop);
    })(last);

    render(true); world.goTo(0, false); refresh();
    return { close, world };
  }

  window.Walkthrough = { open };
})();
