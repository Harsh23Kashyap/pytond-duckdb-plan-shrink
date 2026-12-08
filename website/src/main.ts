import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface QueryRow {
  query: string;
  opt_agree: boolean;
  unopt_agree: boolean;
  opt_ms: number;
  unopt_ms: number;
  pandas_ms: number;
  opt_ops: number;
  unopt_ops: number;
}

const PREFS_KEY = "pytond-plan-shrink-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]!);
const fmt = (n: number, d = 1) => n.toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d });
const speedup = (r: QueryRow) => Math.round((r.unopt_ms / r.opt_ms) * 10) / 10;
const shrink = (r: QueryRow) => Math.round((r.unopt_ops / r.opt_ops) * 10) / 10;

function claimText(data: StudyData, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return esc(c.text);
}

function claimP(data: StudyData, id: string, extra = ""): string {
  return `<p class="claim${extra}">${claimText(data, id)} <span class="cid">${id}</span></p>`;
}

function tally(n: number, cls: string): string {
  // One mark per 10 operators, so 3592 operators read as a long run and 73 as a short one.
  const marks = Math.max(1, Math.round(n / 10));
  return `<span class="tally ${cls}" aria-hidden="true">${"<i></i>".repeat(marks)}</span>`;
}

function rail(rows: QueryRow[]): string {
  const w = 640, left = 52, right = 16, rowH = 22, top = 28;
  const h = top + rows.length * rowH + 8;
  const lo = Math.log10(3), hi = Math.log10(5000);
  const x = (v: number) => left + ((Math.log10(v) - lo) / (hi - lo)) * (w - left - right);
  const ticks = [3, 10, 30, 100, 300, 1000, 3000];
  let s = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-labelledby="rail-title" class="rail"><title id="rail-title">Physical operators per TPC-H query, unoptimized plan as a ring and optimized plan as a dot, log scale</title>`;
  for (const t of ticks) {
    s += `<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="${top - 6}" y2="${h - 4}"/><text class="tick" x="${x(t)}" y="${top - 12}" text-anchor="middle">${t}</text>`;
  }
  rows.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    s += `<g class="row" data-row="${r.query}"><rect class="band" x="0" y="${y - rowH / 2}" width="${w}" height="${rowH}"/>`;
    s += `<text class="qid" x="8" y="${y + 4}">${r.query}</text>`;
    s += `<line class="link" x1="${x(r.opt_ops)}" x2="${x(r.unopt_ops)}" y1="${y}" y2="${y}"/>`;
    s += `<circle class="ring" cx="${x(r.unopt_ops)}" cy="${y}" r="5"/><circle class="dot" cx="${x(r.opt_ops)}" cy="${y}" r="5"/></g>`;
  });
  return s + "</svg>";
}

function sheet(r: QueryRow, data: StudyData): string {
  const agree = (ok: boolean) => (ok ? "agrees with pandas" : `<span class="warn">disagrees with pandas</span>`);
  const q21 = r.query === "q21" ? `<p class="note">Row counts for this query: ${claimText(data, "C5")} <span class="cid">C5</span></p>` : "";
  return `<article class="sheet" aria-label="Evidence for ${r.query}">
    <h3><span class="mono">${r.query}</span></h3>
    <dl class="pair-list">
      <dt>Operators, unoptimized plan</dt><dd class="mono">${r.unopt_ops}</dd>
      <dt>Operators, optimized plan</dt><dd class="mono accent">${r.opt_ops}</dd>
      <dt>Plan shrink</dt><dd class="mono">${fmt(shrink(r))}x fewer operators</dd>
      <dt>Median time, unoptimized SQL</dt><dd class="mono">${fmt(r.unopt_ms, 2)} ms</dd>
      <dt>Median time, optimized SQL</dt><dd class="mono">${fmt(r.opt_ms, 2)} ms</dd>
      <dt>Median time, pandas</dt><dd class="mono">${fmt(r.pandas_ms, 2)} ms</dd>
      <dt>Optimized over unoptimized</dt><dd class="mono">${fmt(speedup(r))}x faster</dd>
      <dt>Optimized SQL result</dt><dd>${agree(r.opt_agree)}</dd>
      <dt>Unoptimized SQL result</dt><dd>${agree(r.unopt_agree)}</dd>
    </dl>${q21}
  </article>`;
}

function render(data: StudyData): void {
  const rows = data.queries as QueryRow[];
  if (!Array.isArray(rows) || rows.length === 0) throw new Error("no query rows");
  const ids = rows.map((r) => r.query);
  const prefs = readPrefs(PREFS_KEY, { query: "q21", compare: "" });
  let current = ids.includes(prefs.query) ? prefs.query : "q21";
  let compare = ids.includes(prefs.compare) && prefs.compare !== current ? prefs.compare : "";
  const saved = rows.find((r) => r.query === "q21")!;

  app.innerHTML = `
  <header class="lead">
    <div class="lead-text">
      <p class="kicker">TPC-H, PyTond's SQL on DuckDB</p>
      <h1>Does PyTond's plan optimization still pay on a newer DuckDB?</h1>
      <p class="question">PyTond turns a pandas or NumPy program into SQL and optimizes it on the way. We asked whether its optimized SQL beats its unoptimized SQL by a different margin on DuckDB 0.10.1 than on DuckDB 1.4.1.</p>
      <h2 class="h-small">What the paper showed, on DuckDB 0.9.1</h2>
      ${claimP(data, "C7")}
      <h2 class="h-small">What we measured, on DuckDB 1.4.1 at scale factor 0.1</h2>
      ${claimP(data, "C6")}
      <h2 class="h-small">The version comparison, at scale factor 1</h2>
      ${claimP(data, "C1")}
      <p class="control">Control: ${claimText(data, "C3")} <span class="cid">C3</span></p>
      <p><a class="action" href="#bench">Open the query bench</a></p>
    </div>
    <figure class="saved">
      <figcaption>Saved case: TPC-H <span class="mono">q21</span>, DuckDB 1.4.1, scale factor 0.1</figcaption>
      <p class="tally-row"><span class="tally-label">Unoptimized plan</span><span class="mono">${saved.unopt_ops} operators</span></p>
      ${tally(saved.unopt_ops, "ink")}
      <p class="tally-row"><span class="tally-label">Optimized plan</span><span class="mono accent">${saved.opt_ops} operators</span></p>
      ${tally(saved.opt_ops, "acc")}
      <p class="fine">One mark per 10 physical operators. ${claimText(data, "C9")} <span class="cid">C9</span></p>
    </figure>
  </header>

  <section class="halves" aria-labelledby="h-halves">
    <h2 id="h-halves">The paper and our study</h2>
    <div class="stack-grid">
      <div class="half">
        <h3>The paper: PyTond, DuckDB 0.9.1, TPC-H scale factor 1</h3>
        <p><strong>What it set out to do.</strong> Push Python data science work down into database engines, instead of running it in pandas and NumPy.</p>
        <p><strong>Method in plain terms.</strong> PyTond translates each pandas or NumPy program into its own intermediate representation, TondIR, applies optimizations at that level, and emits SQL that the engine runs. For comparison it also emits unoptimized SQL, standing in for the earlier Grizzly approach. The paper times both on all TPC-H queries and checks results against pandas.</p>
        ${claimP(data, "C7")}
        <p>Over pandas, the paper reports 3.6x on the same queries, quoted in claim C8 below.</p>
      </div>
      <div class="half">
        <h3>What we reproduced: DuckDB 1.4.1, TPC-H scale factor 0.1</h3>
        <p>We ran the released PyTond translator on one Apple Silicon laptop with 1 thread, the same SQL on every engine.</p>
        ${claimP(data, "C4")}
        ${claimP(data, "C5")}
        ${claimP(data, "C6")}
        ${claimP(data, "C8")}
        <p><strong>How close we came.</strong> The ordering matches the paper on every query. The size of the gain does not: our setup differs in engine version, scale factor and CPU, so the gap is a difference in setup.</p>
      </div>
      <div class="half">
        <h3>Our extension: DuckDB 0.10.1 against 1.4.1 at TPC-H scale factor 1</h3>
        <p>The sealed question was whether the optimized-over-unoptimized gain changes between the two engine versions. It did not finish.</p>
        ${claimP(data, "C1")}
        ${claimP(data, "C2")}
        ${claimP(data, "C3")}
        ${claimP(data, "C10")}
        ${claimP(data, "C11")}
        ${claimP(data, "C13")}
      </div>
    </div>
  </section>

  <section aria-labelledby="h-chart">
    <h2 id="h-chart">Plan size per query, DuckDB 1.4.1, TPC-H scale factor 0.1</h2>
    ${claimP(data, "C9")}
    <p class="legend"><span class="key-ring" aria-hidden="true"></span> unoptimized plan <span class="key-dot" aria-hidden="true"></span> optimized plan, physical operators on a log scale</p>
    <div class="scroll-region" role="region" aria-label="Plan shrink chart, scrolls sideways on narrow screens" tabindex="0">${rail(rows)}</div>
    <div class="play">
      <button id="play" type="button">Step through the queries</button>
      <button id="pause" type="button">Pause</button>
      <span id="playstate" class="mono" aria-live="polite">paused</span>
    </div>
  </section>

  <section id="bench" aria-labelledby="h-bench">
    <h2 id="h-bench">Query bench, DuckDB 1.4.1, TPC-H scale factor 0.1</h2>
    <p>Pick a query to see its plan sizes, timings and agreement with pandas. Figures come from the validated run record behind claims C5, C6 and C9; times are the median of 5 timed runs.</p>
    <div class="bench">
      <div class="qlist" role="group" aria-label="TPC-H queries">
        ${ids.map((q) => `<button type="button" class="qbtn mono" data-q="${q}" aria-pressed="false">${q}</button>`).join("")}
      </div>
      <div class="bench-main">
        <label class="cmp">Compare with
          <select id="compare"><option value="">no second query</option>${ids.map((q) => `<option value="${q}">${q}</option>`).join("")}</select>
        </label>
        <div id="sheets" class="stack-grid" aria-live="polite"></div>
        <button id="export" type="button" class="primary">Export comparison sheet</button>
        <p class="fine">The export is a JSON file with the package version, the data sha256 and the claim ids it rests on. <span class="mono">website/tools/check_export.py</span> checks it against the bundled data.</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="h-more">
    <h2 id="h-more">Methods, limits, evidence and sources</h2>
    <details><summary>Methods</summary>
      <p>TPC-H data generated by DuckDB's tpch extension and stored as parquet. Each query: 5 warm-up runs, then 5 timed runs, median per query. Results compared with the pandas reference after dropping PyTond's generated ID column. Operator counts read from DuckDB's JSON plans. The study protocol was sealed before the scale factor 1 run.</p>
      ${claimP(data, "C12")}
    </details>
    <details><summary>Limits</summary>
      <p>One arm64 machine, 1 thread, two DuckDB versions. Nothing here speaks to DuckDB 0.9.1, the version the paper used. The SQL comes from the released translator, not necessarily the version used for the paper. The development slice is small, so fixed overheads weigh more than at scale factor 1.</p>
    </details>
    <details><summary>Evidence labels and claim ids</summary>
      <p>Each claim on this page carries its id. Labels used: actual local execution, clean rerun, separately implemented local validation, proposed and unrun.</p>
      <ul class="claims">${data.claims.map((c) => `<li><span class="cid">${c.id}</span> ${esc(c.text)}</li>`).join("")}</ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>PyTond paper, arXiv 2407.11616v1 (<a href="https://arxiv.org/abs/2407.11616">arxiv.org/abs/2407.11616</a>). PyTond code at <a href="https://github.com/edin-dal/pytond">github.com/edin-dal/pytond</a>; it has no license file, so none of its code is copied here. Design review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</p>
      <p class="fine">Data sha256 <span class="mono">${esc(data.data_sha256.slice(0, 16))}</span>, package version <span class="mono">${esc(data.package_version)}</span>.</p>
    </details>
  </section>`;

  const sheets = app.querySelector<HTMLElement>("#sheets")!;
  const select = app.querySelector<HTMLSelectElement>("#compare")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;

  function show(): void {
    app.querySelectorAll<HTMLButtonElement>(".qbtn").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.q === current)));
    app.querySelectorAll<SVGGElement>(".row").forEach((g) => g.classList.toggle("on", g.dataset.row === current || g.dataset.row === compare));
    const picked = [current, compare].filter(Boolean).map((q) => rows.find((r) => r.query === q)!);
    sheets.innerHTML = picked.map((r) => sheet(r, data)).join("");
    select.value = compare;
    writePrefs(PREFS_KEY, { query: current, compare });
  }

  app.querySelectorAll<HTMLButtonElement>(".qbtn").forEach((b) => b.addEventListener("click", () => {
    current = b.dataset.q!;
    if (compare === current) compare = "";
    show();
  }));
  select.addEventListener("change", () => { compare = select.value === current ? "" : select.value; show(); });

  app.querySelector("#export")!.addEventListener("click", () => {
    const picked = [current, compare].filter(Boolean).map((q) => rows.find((r) => r.query === q)!);
    downloadJson(`pytond-query-comparison-${picked.map((r) => r.query).join("-")}.json`, {
      kind: "pytond-query-comparison",
      setting: "DuckDB 1.4.1, TPC-H scale factor 0.1, 1 thread, median of 5 timed runs",
      queries: picked.map((r) => ({ ...r, speedup: speedup(r) })),
    }, data, ["C5", "C6", "C9"]);
  });

  const pb = new Playback(ids.length, 900, (i) => { current = ids[i]; if (compare === current) compare = ""; show(); },
    (s) => { playState.textContent = s; });
  playBtn.addEventListener("click", () => { pb.reset(); pb.play(); });
  app.querySelector("#pause")!.addEventListener("click", () => pb.pause());
  const applyMotion = () => { playBtn.hidden = reducedMotion.matches; app.querySelector<HTMLElement>("#pause")!.hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
  show();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    app.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
