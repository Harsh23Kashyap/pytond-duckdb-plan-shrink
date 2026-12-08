(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))i(s);new MutationObserver(s=>{for(const o of s)if(o.type==="childList")for(const l of o.addedNodes)l.tagName==="LINK"&&l.rel==="modulepreload"&&i(l)}).observe(document,{childList:!0,subtree:!0});function n(s){const o={};return s.integrity&&(o.integrity=s.integrity),s.referrerPolicy&&(o.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?o.credentials="include":s.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function i(s){if(s.ep)return;s.ep=!0;const o=n(s);fetch(s.href,o)}})();async function T(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function L(e,t,n,i){const s={schema:1,package_version:n.package_version,data_sha256:n.data_sha256,claim_ids:i,exported_at:new Date().toISOString(),...t},o=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),l=document.createElement("a");l.href=URL.createObjectURL(o),l.download=e,l.click(),URL.revokeObjectURL(l.href)}const w=window.matchMedia("(prefers-reduced-motion: reduce)");class _{constructor(t,n,i,s){this.steps=t,this.intervalMs=n,this.onStep=i,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(w.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function z(e,t){try{const n=localStorage.getItem(e);if(!n)return t;const i=JSON.parse(n);return typeof i=="object"&&i!==null?{...t,...i}:t}catch{return t}}function B(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}const k="pytond-plan-shrink-prefs",m=document.querySelector("#status"),C=document.querySelector("#error"),p=document.querySelector("#app"),$=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),f=(e,t=1)=>e.toLocaleString("en-GB",{minimumFractionDigits:t,maximumFractionDigits:t}),D=e=>Math.round(e.unopt_ms/e.opt_ms*10)/10,E=e=>Math.round(e.unopt_ops/e.opt_ops*10)/10;function b(e,t){const n=e.claims.find(i=>i.id===t);if(!n)throw new Error(`claim ${t} missing`);return $(n.text)}function d(e,t,n=""){return`<p class="claim${n}">${b(e,t)} <span class="cid">${t}</span></p>`}function x(e,t){const n=Math.max(1,Math.round(e/10));return`<span class="tally ${t}" aria-hidden="true">${"<i></i>".repeat(n)}</span>`}function O(e){const l=28+e.length*22+8,g=Math.log10(3),y=Math.log10(5e3),h=r=>52+(Math.log10(r)-g)/(y-g)*572,q=[3,10,30,100,300,1e3,3e3];let u=`<svg viewBox="0 0 640 ${l}" role="img" aria-labelledby="rail-title" class="rail"><title id="rail-title">Physical operators per TPC-H query, unoptimized plan as a ring and optimized plan as a dot, log scale</title>`;for(const r of q)u+=`<line class="grid" x1="${h(r)}" x2="${h(r)}" y1="22" y2="${l-4}"/><text class="tick" x="${h(r)}" y="16" text-anchor="middle">${r}</text>`;return e.forEach((r,v)=>{const a=28+v*22+11;u+=`<g class="row" data-row="${r.query}"><rect class="band" x="0" y="${a-22/2}" width="640" height="22"/>`,u+=`<text class="qid" x="8" y="${a+4}">${r.query}</text>`,u+=`<line class="link" x1="${h(r.opt_ops)}" x2="${h(r.unopt_ops)}" y1="${a}" y2="${a}"/>`,u+=`<circle class="ring" cx="${h(r.unopt_ops)}" cy="${a}" r="5"/><circle class="dot" cx="${h(r.opt_ops)}" cy="${a}" r="5"/></g>`}),u+"</svg>"}function M(e,t){const n=s=>s?"agrees with pandas":'<span class="warn">disagrees with pandas</span>',i=e.query==="q21"?`<p class="note">Row counts for this query: ${b(t,"C5")} <span class="cid">C5</span></p>`:"";return`<article class="sheet" aria-label="Evidence for ${e.query}">
    <h3><span class="mono">${e.query}</span></h3>
    <dl class="pair-list">
      <dt>Operators, unoptimized plan</dt><dd class="mono">${e.unopt_ops}</dd>
      <dt>Operators, optimized plan</dt><dd class="mono accent">${e.opt_ops}</dd>
      <dt>Plan shrink</dt><dd class="mono">${f(E(e))}x fewer operators</dd>
      <dt>Median time, unoptimized SQL</dt><dd class="mono">${f(e.unopt_ms,2)} ms</dd>
      <dt>Median time, optimized SQL</dt><dd class="mono">${f(e.opt_ms,2)} ms</dd>
      <dt>Median time, pandas</dt><dd class="mono">${f(e.pandas_ms,2)} ms</dd>
      <dt>Optimized over unoptimized</dt><dd class="mono">${f(D(e))}x faster</dd>
      <dt>Optimized SQL result</dt><dd>${n(e.opt_agree)}</dd>
      <dt>Unoptimized SQL result</dt><dd>${n(e.unopt_agree)}</dd>
    </dl>${i}
  </article>`}function H(e){const t=e.queries;if(!Array.isArray(t)||t.length===0)throw new Error("no query rows");const n=t.map(a=>a.query),i=z(k,{query:"q21",compare:""});let s=n.includes(i.query)?i.query:"q21",o=n.includes(i.compare)&&i.compare!==s?i.compare:"";const l=t.find(a=>a.query==="q21");p.innerHTML=`
  <header class="lead">
    <div class="lead-text">
      <p class="kicker">TPC-H, PyTond's SQL on DuckDB</p>
      <h1>Does PyTond's plan optimization still pay on a newer DuckDB?</h1>
      <p class="question">PyTond turns a pandas or NumPy program into SQL and optimizes it on the way. We asked whether its optimized SQL beats its unoptimized SQL by a different margin on DuckDB 0.10.1 than on DuckDB 1.4.1.</p>
      <h2 class="h-small">What the paper showed, on DuckDB 0.9.1</h2>
      ${d(e,"C7")}
      <h2 class="h-small">What we measured, on DuckDB 1.4.1 at scale factor 0.1</h2>
      ${d(e,"C6")}
      <h2 class="h-small">The version comparison, at scale factor 1</h2>
      ${d(e,"C1")}
      <p class="control">Control: ${b(e,"C3")} <span class="cid">C3</span></p>
      <p><a class="action" href="#bench">Open the query bench</a></p>
    </div>
    <figure class="saved">
      <figcaption>Saved case: TPC-H <span class="mono">q21</span>, DuckDB 1.4.1, scale factor 0.1</figcaption>
      <p class="tally-row"><span class="tally-label">Unoptimized plan</span><span class="mono">${l.unopt_ops} operators</span></p>
      ${x(l.unopt_ops,"ink")}
      <p class="tally-row"><span class="tally-label">Optimized plan</span><span class="mono accent">${l.opt_ops} operators</span></p>
      ${x(l.opt_ops,"acc")}
      <p class="fine">One mark per 10 physical operators. ${b(e,"C9")} <span class="cid">C9</span></p>
    </figure>
  </header>

  <section class="halves" aria-labelledby="h-halves">
    <h2 id="h-halves">The paper and our study</h2>
    <div class="stack-grid">
      <div class="half">
        <h3>The paper: PyTond, DuckDB 0.9.1, TPC-H scale factor 1</h3>
        <p><strong>What it set out to do.</strong> Push Python data science work down into database engines, instead of running it in pandas and NumPy.</p>
        <p><strong>Method in plain terms.</strong> PyTond translates each pandas or NumPy program into its own intermediate representation, TondIR, applies optimizations at that level, and emits SQL that the engine runs. For comparison it also emits unoptimized SQL, standing in for the earlier Grizzly approach. The paper times both on all TPC-H queries and checks results against pandas.</p>
        ${d(e,"C7")}
        <p>Over pandas, the paper reports 3.6x on the same queries, quoted in claim C8 below.</p>
      </div>
      <div class="half">
        <h3>What we reproduced: DuckDB 1.4.1, TPC-H scale factor 0.1</h3>
        <p>We ran the released PyTond translator on one Apple Silicon laptop with 1 thread, the same SQL on every engine.</p>
        ${d(e,"C4")}
        ${d(e,"C5")}
        ${d(e,"C6")}
        ${d(e,"C8")}
        <p><strong>How close we came.</strong> The ordering matches the paper on every query. The size of the gain does not: our setup differs in engine version, scale factor and CPU, so the gap is a difference in setup.</p>
      </div>
      <div class="half">
        <h3>Our extension: DuckDB 0.10.1 against 1.4.1 at TPC-H scale factor 1</h3>
        <p>The sealed question was whether the optimized-over-unoptimized gain changes between the two engine versions. It did not finish.</p>
        ${d(e,"C1")}
        ${d(e,"C2")}
        ${d(e,"C3")}
        ${d(e,"C10")}
        ${d(e,"C11")}
        ${d(e,"C13")}
      </div>
    </div>
  </section>

  <section aria-labelledby="h-chart">
    <h2 id="h-chart">Plan size per query, DuckDB 1.4.1, TPC-H scale factor 0.1</h2>
    ${d(e,"C9")}
    <p class="legend"><span class="key-ring" aria-hidden="true"></span> unoptimized plan <span class="key-dot" aria-hidden="true"></span> optimized plan, physical operators on a log scale</p>
    <div class="scroll-region" role="region" aria-label="Plan shrink chart, scrolls sideways on narrow screens" tabindex="0">${O(t)}</div>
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
        ${n.map(a=>`<button type="button" class="qbtn mono" data-q="${a}" aria-pressed="false">${a}</button>`).join("")}
      </div>
      <div class="bench-main">
        <label class="cmp">Compare with
          <select id="compare"><option value="">no second query</option>${n.map(a=>`<option value="${a}">${a}</option>`).join("")}</select>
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
      ${d(e,"C12")}
    </details>
    <details><summary>Limits</summary>
      <p>One arm64 machine, 1 thread, two DuckDB versions. Nothing here speaks to DuckDB 0.9.1, the version the paper used. The SQL comes from the released translator, not necessarily the version used for the paper. The development slice is small, so fixed overheads weigh more than at scale factor 1.</p>
    </details>
    <details><summary>Evidence labels and claim ids</summary>
      <p>Each claim on this page carries its id. Labels used: actual local execution, clean rerun, separately implemented local validation, proposed and unrun.</p>
      <ul class="claims">${e.claims.map(a=>`<li><span class="cid">${a.id}</span> ${$(a.text)}</li>`).join("")}</ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>PyTond paper, arXiv 2407.11616v1 (<a href="https://arxiv.org/abs/2407.11616">arxiv.org/abs/2407.11616</a>). PyTond code at <a href="https://github.com/edin-dal/pytond">github.com/edin-dal/pytond</a>; it has no license file, so none of its code is copied here. Design review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</p>
      <p class="fine">Data sha256 <span class="mono">${$(e.data_sha256.slice(0,16))}</span>, package version <span class="mono">${$(e.package_version)}</span>.</p>
    </details>
  </section>`;const g=p.querySelector("#sheets"),y=p.querySelector("#compare"),h=p.querySelector("#play"),q=p.querySelector("#playstate");function u(){p.querySelectorAll(".qbtn").forEach(c=>c.setAttribute("aria-pressed",String(c.dataset.q===s))),p.querySelectorAll(".row").forEach(c=>c.classList.toggle("on",c.dataset.row===s||c.dataset.row===o));const a=[s,o].filter(Boolean).map(c=>t.find(S=>S.query===c));g.innerHTML=a.map(c=>M(c,e)).join(""),y.value=o,B(k,{query:s,compare:o})}p.querySelectorAll(".qbtn").forEach(a=>a.addEventListener("click",()=>{s=a.dataset.q,o===s&&(o=""),u()})),y.addEventListener("change",()=>{o=y.value===s?"":y.value,u()}),p.querySelector("#export").addEventListener("click",()=>{const a=[s,o].filter(Boolean).map(c=>t.find(S=>S.query===c));L(`pytond-query-comparison-${a.map(c=>c.query).join("-")}.json`,{kind:"pytond-query-comparison",setting:"DuckDB 1.4.1, TPC-H scale factor 0.1, 1 thread, median of 5 timed runs",queries:a.map(c=>({...c,speedup:D(c)}))},e,["C5","C6","C9"])});const r=new _(n.length,900,a=>{s=n[a],o===s&&(o=""),u()},a=>{q.textContent=a});h.addEventListener("click",()=>{r.reset(),r.play()}),p.querySelector("#pause").addEventListener("click",()=>r.pause());const v=()=>{h.hidden=w.matches,p.querySelector("#pause").hidden=w.matches};w.addEventListener("change",v),v(),u()}async function P(){m.hidden=!1,m.setAttribute("aria-busy","true"),m.textContent="Loading saved results",C.hidden=!0;try{const e=await T();H(e),p.hidden=!1,p.setAttribute("data-ready",""),m.setAttribute("aria-busy","false"),m.textContent="Saved results loaded",m.hidden=!0}catch{p.hidden=!0,m.setAttribute("aria-busy","false"),m.textContent="",C.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{P()});P();
