/* Animated perovskite lattice behind every page header.
   A 2D projection of corner-sharing BX6 octahedra (diamonds), A-site cations in the cavities,
   and a few mobile ions (amber) hopping between halide sites: a nod to ion migration.
   Respects prefers-reduced-motion and pauses when the header is off screen or the tab is hidden. */
(function () {
  const header = document.querySelector(".header");
  if (!header) return;
  // kicker line above the title, derived from the active nav link (skipped if the page has its own)
  const box = header.querySelector(".container");
  if (box && !header.querySelector(".pv-kicker")) {
    const links = [...document.querySelectorAll(".nav-bar a")];
    const act = links.findIndex(a => a.classList.contains("active"));
    const name = act >= 0 ? links[act].textContent.trim().toLowerCase() : "";
    const kinds = { trends: "method · trend clues", explorer: "tool · paper explorer", references: "index · references" };
    const k = document.createElement("div");
    k.className = "pv-kicker";
    k.textContent = kinds[name] || (act > 0 && act <= 7 ? `§0${act} · review section · ${name}` : "living review");
    box.prepend(k);
  }
  const canvas = document.createElement("canvas");
  canvas.className = "pv-lattice";
  canvas.setAttribute("aria-hidden", "true");
  header.prepend(canvas);
  const ctx = canvas.getContext("2d");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const accent = getComputedStyle(document.documentElement).getPropertyValue("--primary").trim() || "#378add";

  let W = 0, H = 0, dpr = 1, cell = 46, ions = [], t0 = performance.now(), running = true, raf = 0;

  function resize() {
    const r = header.getBoundingClientRect();
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = r.width; H = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    cell = W < 700 ? 38 : 46;
    seedIons();
    if (!running || reduce) draw(0);
  }

  // halide sites sit on the edge midpoints of the square B-site grid; ions hop between neighbours
  function seedIons() {
    const cols = Math.ceil(W / cell) + 2, rows = Math.ceil(H / cell) + 2;
    const n = W < 700 ? 4 : 7;
    ions = Array.from({ length: n }, (_, k) => {
      const i = Math.floor(cols * (0.35 + 0.6 * ((k * 0.618) % 1))), j = Math.floor(rows * ((k * 0.382) % 1));
      return { x: i * cell, y: j * cell + cell / 2, tx: 0, ty: 0, p: Math.random(), speed: 0.35 + Math.random() * 0.35 };
    });
    ions.forEach(pickTarget);
  }
  function pickTarget(o) {
    const opts = [[cell / 2, cell / 2], [-cell / 2, cell / 2], [cell / 2, -cell / 2], [-cell / 2, -cell / 2]];
    const [dx, dy] = opts[Math.floor(Math.random() * 4)];
    o.sx = o.x; o.sy = o.y; o.tx = o.x + dx; o.ty = o.y + dy; o.p = 0;
    if (o.tx < -cell || o.tx > W + cell || o.ty < -cell || o.ty > H + cell) { o.tx = o.x - dx; o.ty = o.y - dy; }
  }

  function draw(time) {
    const t = (time - t0) / 1000;
    ctx.clearRect(0, 0, W, H);
    // fade the lattice towards the text side so the title stays readable
    const fade = ctx.createLinearGradient(0, 0, W, 0);
    fade.addColorStop(0, "rgba(181,212,244,0.05)");
    fade.addColorStop(0.45, "rgba(181,212,244,0.16)");
    fade.addColorStop(1, "rgba(181,212,244,0.30)");
    const drift = reduce ? 0 : Math.sin(t * 0.15) * 4;
    const cols = Math.ceil(W / cell) + 2, rows = Math.ceil(H / cell) + 2;
    ctx.lineWidth = 1;
    ctx.strokeStyle = fade;
    // octahedra drawn as diamonds around each B site, slightly tilted (octahedral tilting)
    for (let i = -1; i < cols; i++) {
      for (let j = -1; j < rows; j++) {
        const cx = i * cell + drift, cy = j * cell + cell / 2;
        const tilt = ((i + j) % 2 ? 1 : -1) * (reduce ? 0.06 : 0.06 + 0.03 * Math.sin(t * 0.6 + i * 0.4 + j * 0.3));
        const r = cell / 2;
        ctx.beginPath();
        for (let k = 0; k < 4; k++) {
          const a = tilt + k * Math.PI / 2;
          const x = cx + r * Math.cos(a), y = cy + r * Math.sin(a);
          k ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
        }
        ctx.closePath(); ctx.stroke();
      }
    }
    // B sites (small) and A-site cations (larger, in the cavities)
    for (let i = -1; i < cols; i++) {
      for (let j = -1; j < rows; j++) {
        const x = i * cell + drift, y = j * cell + cell / 2;
        const w = Math.min(1, Math.max(0, x / W));
        ctx.fillStyle = `rgba(181,212,244,${0.12 + 0.35 * w})`;
        ctx.beginPath(); ctx.arc(x, y, 1.6, 0, 7); ctx.fill();
        ctx.fillStyle = `rgba(55,138,221,${0.06 + 0.22 * w})`;
        ctx.beginPath(); ctx.arc(x + cell / 2, y + cell / 2, 3.2, 0, 7); ctx.fill();
      }
    }
    // mobile ions with a short trail
    ions.forEach(o => {
      if (!reduce) {
        o.p += 0.004 * o.speed * 60 / 60;
        if (o.p >= 1) { o.x = o.tx; o.y = o.ty; pickTarget(o); }
      }
      const e = o.p < 0.5 ? 2 * o.p * o.p : 1 - Math.pow(-2 * o.p + 2, 2) / 2;
      const x = o.sx + (o.tx - o.sx) * e + drift, y = o.sy + (o.ty - o.sy) * e;
      const g = ctx.createRadialGradient(x, y, 0, x, y, 12);
      g.addColorStop(0, "rgba(250,199,117,0.9)"); g.addColorStop(1, "rgba(250,199,117,0)");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 12, 0, 7); ctx.fill();
      ctx.fillStyle = "#fac775"; ctx.beginPath(); ctx.arc(x, y, 2.4, 0, 7); ctx.fill();
    });
    // a soft glow in the page's accent colour, bottom right
    const glow = ctx.createRadialGradient(W * 0.9, H * 1.1, 0, W * 0.9, H * 1.1, H * 1.2);
    glow.addColorStop(0, hexA(accent, 0.18)); glow.addColorStop(1, hexA(accent, 0));
    ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);
  }
  function hexA(c, a) {
    const m = /^#?([0-9a-f]{6})$/i.exec(c);
    if (!m) return `rgba(55,138,221,${a})`;
    const n = parseInt(m[1], 16);
    return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;
  }

  function loop(time) { draw(time); if (running) raf = requestAnimationFrame(loop); }
  function start() { if (reduce || running) return; running = true; raf = requestAnimationFrame(loop); }
  function stop() { running = false; cancelAnimationFrame(raf); }

  resize();
  window.addEventListener("resize", resize);
  if (reduce) { running = false; draw(0); return; }
  raf = requestAnimationFrame(loop);
  new IntersectionObserver(es => es[0].isIntersecting ? start() : stop()).observe(header);
  document.addEventListener("visibilitychange", () => document.hidden ? stop() : start());
})();
