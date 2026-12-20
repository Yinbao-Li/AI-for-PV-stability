/* Shared helpers for the PV Stability living review: themes, BibTeX, reading list,
   and the in-page toolbar for section pages. Requires data/papers.js loaded first. */
(function () {
  const P = window.PV_PAPERS || [];
  const byN = new Map(P.map(p => [p.n, p]));

  // ---- Themes: keyword rules applied to title + summary + tags (work for v4 title-only entries too)
  const THEMES = [
    ["AI / ML", /machine.learning|\bml\b|neural|bayesian|data.driven|artificial intelligence|self.driving|robot|autonomous|inverse design|language model|\bllm\b|shap|interpretable|deep learning|active learning|computer vision|graph neural/i],
    ["Outdoor & field", /outdoor|field|diurnal|energy yield|real.world|solar farm/i],
    ["Accelerated testing", /damp.heat|\bisos\b|iec 61215|thermal cycl|accelerated|85 ?°c/i],
    ["Ion migration & halides", /ion migration|segregation|mobile ion|iodide|halide mixing|field screening/i],
    ["Moisture & oxygen", /moisture|water|humid|oxygen/i],
    ["Light & UV", /\buv\b|photo|illumination|light.cycling|light.induced/i],
    ["Heat", /thermal|temperature|heat|85 ?°c/i],
    ["Reverse bias & shading", /reverse.bias|shading/i],
    ["Lead-free / Sn", /\btin\b|\bsn\b|sn\(|snI|lead.free|fasni/i],
    ["Tandem", /tandem/i],
    ["Scale-up & modules", /module|scalable|blade|slot.die|spray|large.area|minimodule|manufactur/i],
    ["Transport layers & SAMs", /self.assembled|\bsams?\b|hole.transport|\bhtl\b|\bhtm|electron.transport|electron.extraction|nio/i],
    ["Encapsulation & lead safety", /encapsul|barrier|lead leakage|sequestration|trapping lead/i],
    ["Data & standards", /database|dataset|consensus|reporting|fair\b|comparab|protocol/i],
    ["Review", /\breview\b|progress|perspective|challenges|current issues|future avenues/i],
  ];
  function themesOf(p) {
    const txt = [p.t, p.sum || "", (p.tags || []).join(" "), p.k || ""].join(" ");
    const r = THEMES.filter(([, re]) => re.test(txt)).map(([name]) => name);
    return r.length ? r : ["Other"];
  }
  P.forEach(p => { p.th = themesOf(p); });

  // ---- BibTeX
  function bibKey(p) {
    const sur = (p.a || "anon").replace(/ et al\.?/, "").split(/\s+/).pop().normalize("NFD").replace(/[^A-Za-z]/g, "") || "anon";
    const w = (p.t.match(/[A-Za-z]{4,}/) || ["paper"])[0].toLowerCase();
    return sur.toLowerCase() + p.y + w;
  }
  function bibtex(p) {
    const f = [["title", "{" + p.t + "}"], ["author", (p.a || "").replace(/ et al\.?$/, " and others")], ["year", p.y]];
    if (p.j) f.push(["journal", p.j]);
    if (p.d) f.push(["doi", p.d]);
    f.push(["note", "PV Stability Living Review [" + p.n + "], section " + p.s]);
    return "@article{" + bibKey(p) + ",\n" + f.map(([k, v]) => "  " + k + " = {" + v + "}").join(",\n") + "\n}";
  }

  // ---- Reading list (per-viewer convenience; must survive storage being unavailable)
  const KEY = "pv-reading-list";
  let memList = [];
  function getList() { try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return memList; } }
  function setList(a) { memList = a; try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {} document.dispatchEvent(new CustomEvent("pv-list")); }
  function toggle(n) { const a = getList(); const i = a.indexOf(n); i >= 0 ? a.splice(i, 1) : a.push(n); setList(a); return i < 0; }

  function copy(text, btn) {
    const done = () => { if (btn) { const o = btn.innerHTML; btn.innerHTML = '<i class="fas fa-check"></i> Copied'; setTimeout(() => btn.innerHTML = o, 1200); } };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, () => fallback());
    else fallback();
    function fallback() { const ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); } catch (e) {} ta.remove(); done(); }
  }
  function download(name, text) {
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: "text/plain" })); a.download = name;
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }

  window.PV = { P, byN, THEMES: THEMES.map(t => t[0]).concat(["Other"]), themesOf, bibtex, getList, setList, toggle, copy, download };

  // ---- Section-page toolbar: search, AI-relevance filter, collapse, star & cite on every card
  function sectionToolbar() {
    const content = document.querySelector(".container.content");
    const cards = [...document.querySelectorAll(".paper-card")];
    if (!content || !cards.length || content.dataset.pvToolbar) return;
    content.dataset.pvToolbar = "1";
    // v5 cards carry the global number; v4 cards are matched on a normalised title prefix
    // (their on-page numbering predates the reference list).
    const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, "");
    const match = c => {
      if (c.classList.contains("upd")) return byN.get(+c.querySelector(".num").textContent);
      const h = norm(c.querySelector("h4").textContent).slice(0, 24);
      const ay = c.querySelector("h4").textContent.match(/^\s*([^\s,]+) et al\.?,?\s*(\d{4})/);   // cards titled "Surname et al., 2025"
      return P.find(p => p.v === 4 && norm(p.t).startsWith(h)) || P.find(p => p.v === 4 && norm(p.t).includes(h.slice(0, 18)))
        || (ay && P.find(p => p.v === 4 && p.y === +ay[2] && p.a.includes(ay[1])));
    };
    cards.forEach(c => {
      const p = match(c);
      if (!p) return;
      c.dataset.n = p.n; c.dataset.ai = p.ai || "none"; c.dataset.v = p.v;
      const bar = document.createElement("div"); bar.className = "pv-actions";
      bar.innerHTML = `<button class="pv-star" title="Add to reading list"><i class="far fa-star"></i></button>` +
        `<button class="pv-cite" title="Copy BibTeX"><i class="fas fa-quote-right"></i> Cite</button>` +
        `<a class="pv-ex" href="../explore/#n=${p.n}" title="Open in Explorer"><i class="fas fa-compass"></i></a>`;
      c.appendChild(bar);
      bar.querySelector(".pv-cite").onclick = e => copy(bibtex(p), e.currentTarget);
      bar.querySelector(".pv-star").onclick = () => { toggle(p.n); paintStars(); };
    });
    const tb = document.createElement("div"); tb.className = "pv-toolbar";
    tb.innerHTML = `<div class="pv-search"><i class="fas fa-search"></i><input type="search" placeholder="Filter papers on this page…" aria-label="Filter papers on this page"></div>
      <select aria-label="AI relevance"><option value="">All AI relevance</option><option value="high">AI relevance: high</option><option value="medium">AI relevance: medium</option><option value="low">AI relevance: low</option></select>
      <label class="pv-chk" style="display:none"><input type="checkbox"></label>
      <button class="pv-btn" data-act="collapse"><i class="fas fa-compress-alt"></i> Titles only</button>
      <a class="pv-btn" href="../explore/"><i class="fas fa-compass"></i> Explorer</a>
      <span class="pv-count"></span><span class="pv-list"></span>`;
    content.prepend(tb);
    const [q, sel, chk] = [tb.querySelector("input[type=search]"), tb.querySelector("select"), tb.querySelector("input[type=checkbox]")];
    function apply() {
      const s = q.value.trim().toLowerCase(); let shown = 0;
      cards.forEach(c => {
        const ok = (!s || c.textContent.toLowerCase().includes(s)) && (!sel.value || c.dataset.ai === sel.value) && (!chk.checked || c.dataset.v === "5");
        c.style.display = ok ? "" : "none"; if (ok) shown++;
      });
      document.querySelectorAll(".content h2").forEach(h => {   // hide subsection headings with nothing visible
        let el = h.nextElementSibling, any = false;
        while (el && el.tagName !== "H2") { if (el.classList.contains("paper-card") && el.style.display !== "none") any = true; el = el.nextElementSibling; }
        const filtering = s || sel.value || chk.checked;
        h.style.opacity = filtering && !any ? 0.35 : 1;
      });
      tb.querySelector(".pv-count").textContent = `${shown} / ${cards.length} papers`;
    }
    [q, sel, chk].forEach(el => el.addEventListener("input", apply));
    tb.querySelector('[data-act="collapse"]').onclick = e => {
      const on = content.classList.toggle("pv-collapsed");
      e.currentTarget.innerHTML = on ? '<i class="fas fa-expand-alt"></i> Show details' : '<i class="fas fa-compress-alt"></i> Titles only';
    };
    function paintStars() {
      const L = getList();
      cards.forEach(c => { const b = c.querySelector(".pv-star i"); if (b) b.className = L.includes(+c.dataset.n) ? "fas fa-star" : "far fa-star"; });
      tb.querySelector(".pv-list").innerHTML = L.length ? `<a href="../explore/#list=1"><i class="fas fa-star"></i> Reading list (${L.length})</a>` : "";
    }
    document.addEventListener("pv-list", paintStars);
    apply(); paintStars();
  }
  const css = `.pv-toolbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:var(--card,#fff);border:1px solid var(--border);border-radius:10px;padding:10px 12px;margin:0 0 8px;position:sticky;top:58px;z-index:50;box-shadow:0 2px 6px rgba(0,0,0,.04)}
  .pv-search{flex:1 1 220px;display:flex;align-items:center;gap:6px;border:1px solid var(--border);border-radius:8px;padding:6px 10px}.pv-search input{border:none;outline:none;flex:1;font-size:.9rem;background:transparent;color:inherit}
  .pv-toolbar select{border:1px solid var(--border);border-radius:8px;padding:6px 8px;font-size:.85rem;background:var(--card,#fff);color:var(--text)}
  .pv-chk{font-size:.85rem;display:flex;gap:4px;align-items:center}.pv-btn{border:1px solid var(--border);background:var(--card,#fff);border-radius:8px;padding:6px 10px;font-size:.82rem;cursor:pointer;color:var(--text);text-decoration:none}
  .pv-btn:hover{border-color:var(--primary);color:var(--primary)}.pv-count{font-size:.8rem;color:var(--muted)}.pv-list a{font-size:.82rem;color:#b06000;text-decoration:none;font-weight:600}
  .paper-card{position:relative}.pv-actions{display:flex;gap:6px;margin-top:8px}.pv-actions button,.pv-actions a{border:1px solid var(--border);background:var(--card,#fff);border-radius:6px;padding:2px 8px;font-size:.75rem;cursor:pointer;color:var(--muted);text-decoration:none}
  .pv-actions button:hover,.pv-actions a:hover{color:var(--primary);border-color:var(--primary)}.pv-star .fas{color:#e8a200}
  .pv-collapsed .paper-card .abstract,.pv-collapsed .paper-card .keyr,.pv-collapsed .paper-card .tags,.pv-collapsed .paper-card .pmeta{display:none}
  @media (max-width:700px){.pv-toolbar{position:static}}`;
  const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", sectionToolbar); else sectionToolbar();
})();
