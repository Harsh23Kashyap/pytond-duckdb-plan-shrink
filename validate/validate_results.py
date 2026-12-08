"""Independent validator: recomputes counts and endpoints from raw progress.jsonl files.

Uses only the standard library, PROTOCOL.md's definitions (S_q = median unoptimized time over
median optimized time; cohort = queries whose both SQL variants agree with pandas on both engines;
floor 20) and the sha256 lists. Imports nothing from src/ or scripts/.

python3 validate/validate_results.py [out.json]   (default results/dev-and-extension-validation.json)
"""
import copy
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
QUERIES = [f"q{i:02d}" for i in range(1, 23)]
DEV = "results/baseline-dev-sf0.1-duckdb1.4.1-run2/progress.jsonl"
EXT = "results/failed-attempt-3-extension/eval-0.10.1/progress.jsonl"
FLOOR = 20


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        lines = [json.loads(x) for x in f if x.strip()]
    return lines[0]["meta"], lines[1:]


def speedup(r):
    return statistics.median(r["unopt_ms"]) / statistics.median(r["opt_ms"])


def gm(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def summarize(meta, recs, expect_full):
    """Return (stats, problems) for one run, recomputed from raw rows."""
    probs = []
    names = [r.get("query") for r in recs]
    if expect_full and names != QUERIES:
        probs.append(f"query order or membership differs from q01..q22: {names}")
    if not expect_full and names != QUERIES[: len(names)]:
        probs.append(f"partial run is not a prefix of q01..q22 in order: {names}")
    if len(set(names)) != len(names):
        probs.append("duplicate query rows")
    for r in recs:
        for k in ("unopt", "opt"):
            ms = r.get(f"{k}_ms", [])
            if len(ms) != 5 or any((not isinstance(x, (int, float))) or x <= 0 for x in ms):
                probs.append(f"{r.get('query')} {k}: expected 5 positive timings, got {ms}")
            agree, why = r.get(f"{k}_agree"), r.get(f"{k}_why", "")
            if agree is True and why:
                probs.append(f"{r.get('query')} {k}: agree is true but a disagreement reason is recorded")
            if agree is False and not why:
                probs.append(f"{r.get('query')} {k}: agree is false with no reason")
    if probs:
        return None, probs
    s = {q["query"]: speedup(q) for q in recs}
    st = {
        "engine": meta.get("duckdb"), "sf": meta.get("sf"), "threads": meta.get("threads"),
        "n_rows": len(recs),
        "opt_agree": sum(r["opt_agree"] is True for r in recs),
        "unopt_agree": sum(r["unopt_agree"] is True for r in recs),
        "both_agree": sum(r["opt_agree"] is True and r["unopt_agree"] is True for r in recs),
        "opt_faster": sum(v > 1 for v in s.values()),
        "gm_speedup": round(gm(list(s.values())), 3),
        "min_speedup": round(min(s.values()), 1), "max_speedup": round(max(s.values()), 1),
        "sd_log_speedup": round(statistics.stdev([math.log(v) for v in s.values()]), 4),
        "speedup_by_query": {k: round(v, 3) for k, v in s.items()},
        "disagree": {r["query"]: r["unopt_why"] or r["opt_why"] for r in recs if not (r["opt_agree"] and r["unopt_agree"])},
    }
    if all("pandas_ms" in r for r in recs):
        st["gm_opt_over_pandas"] = round(gm([statistics.median(r["pandas_ms"]) / statistics.median(r["opt_ms"]) for r in recs]), 3)
    if all("opt_ops" in r and "unopt_ops" in r for r in recs):
        st["ops"] = {r["query"]: [r["unopt_ops"], r["opt_ops"]] for r in recs}
    return st, []


def check_hash_list(listfile, base):
    bad, n = [], 0
    for line in open(listfile):
        if not line.strip():
            continue
        h, rel = line.split(None, 1)
        p = os.path.join(base, rel.strip())
        n += 1
        if not os.path.exists(p) or sha(p) != h:
            bad.append(rel.strip())
    return n, bad


def validate_dev(meta, recs):
    """Reported numbers for the development slice (results/dev-summary.txt, CONTINUATION.md)."""
    st, probs = summarize(meta, recs, expect_full=True)
    if probs:
        return st, probs
    want = {"n_rows": 22, "opt_agree": 22, "unopt_agree": 21, "opt_faster": 22, "gm_speedup": 13.912,
            "gm_opt_over_pandas": 4.502, "sd_log_speedup": 0.9871}
    for k, v in want.items():
        got = st.get(k)
        if (isinstance(v, float) and abs(got - v) > 0.0015 * max(1, abs(v))) or (isinstance(v, int) and got != v):
            probs.append(f"dev {k}: recomputed {got}, reported {v}")
    if list(st["disagree"]) != ["q21"]:
        probs.append(f"dev disagreeing queries {list(st['disagree'])}, reported only q21")
    elif "(47, 2) vs (37, 2)" not in st["disagree"]["q21"]:
        probs.append("dev q21 reason does not record 47 vs 37 rows")
    if st.get("ops", {}).get("q21") != [3592, 73]:
        probs.append(f"dev q21 operator counts {st.get('ops', {}).get('q21')}, reported [3592, 73]")
    if meta.get("duckdb") != "1.4.1" or meta.get("sf") != 0.1 or meta.get("threads") != 1:
        probs.append(f"dev meta {meta}")
    return st, probs


def validate_ext(meta, recs):
    """Reported exploratory numbers for the failed 0.10.1 SF 1 attempt (results/extension-run.json)."""
    st, probs = summarize(meta, recs, expect_full=False)
    if probs:
        return st, probs
    want = {"n_rows": 6, "opt_agree": 6, "unopt_agree": 6, "gm_speedup": 87.3, "min_speedup": 19.7, "max_speedup": 1975.8}
    for k, v in want.items():
        got = st.get(k)
        tol = 0.05 if isinstance(v, float) else 0
        if abs(got - v) > tol:
            probs.append(f"ext {k}: recomputed {got}, reported {v}")
    if meta.get("duckdb") != "0.10.1" or meta.get("sf") != 1:
        probs.append(f"ext meta {meta}")
    return st, probs


def primary(dev_ext_st):
    """Primary endpoint per PROTOCOL.md needs both engines at SF 1; only one partial engine exists."""
    have_new = os.path.exists(os.path.join(PKG, "results", "eval-1.4.1", "progress.jsonl"))
    cohort = 0 if not have_new else None
    return {"computable": have_new, "paired_cohort": cohort, "floor": FLOOR, "R": None,
            "reason": "no duckdb 1.4.1 SF 1 rows; 0.10.1 has 6 of 22; cohort 0 is under the floor of 20"}


def run_all(dev, ext):
    checks = []
    dmeta, drecs = dev
    emeta, erecs = ext
    dst, dp = validate_dev(dmeta, drecs)
    checks.append({"name": "dev slice counts and geometric means recomputed", "ok": not dp, "detail": "; ".join(dp) or json.dumps({k: dst[k] for k in ("opt_agree", "unopt_agree", "opt_faster", "gm_speedup", "gm_opt_over_pandas", "sd_log_speedup")})})
    est, ep = validate_ext(emeta, erecs)
    checks.append({"name": "0.10.1 partial run counts and speedups recomputed", "ok": not ep, "detail": "; ".join(ep) or json.dumps({k: est[k] for k in ("n_rows", "opt_agree", "unopt_agree", "gm_speedup", "min_speedup", "max_speedup")})})
    return checks, dst, est


def corrupt_tests(dev, ext):
    out = []

    def rejected(d, e):
        c, _, _ = run_all(d, e)
        return not all(x["ok"] for x in c)

    dmeta, drecs = dev
    r = copy.deepcopy(drecs); r[0], r[1] = r[1], r[0]
    out.append({"name": "reorder: swap q01 and q02 rows in dev slice", "rejected": rejected((dmeta, r), ext)})
    r = copy.deepcopy(drecs); r[4]["opt_ms"] = [x * 3 for x in r[4]["opt_ms"]]
    out.append({"name": "score change: q05 optimized timings x3 in dev slice", "rejected": rejected((dmeta, r), ext)})
    r = copy.deepcopy(drecs); del r[10]
    out.append({"name": "membership: drop q11 from dev slice", "rejected": rejected((dmeta, r), ext)})
    r = copy.deepcopy(drecs); r[20]["unopt_agree"] = True; r[20]["unopt_why"] = ""
    out.append({"name": "label flip: q21 unoptimized marked as agreeing", "rejected": rejected((dmeta, r), ext)})
    emeta, erecs = ext
    r = copy.deepcopy(erecs); r[2]["opt_agree"] = False; r[2]["opt_why"] = "planted"
    out.append({"name": "label flip: 0.10.1 q03 optimized marked as disagreeing", "rejected": rejected(dev, (emeta, r))})
    r = copy.deepcopy(erecs); r[1]["unopt_ms"] = [x / 2 for x in r[1]["unopt_ms"]]
    out.append({"name": "score change: 0.10.1 q02 unoptimized timings halved", "rejected": rejected(dev, (emeta, r))})
    r = copy.deepcopy(erecs); r.append(copy.deepcopy(r[0])); r[-1]["query"] = "q08"
    out.append({"name": "membership: planted q08 row in 0.10.1 run", "rejected": rejected(dev, (emeta, r))})
    return out


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "dev-and-extension-validation.json")
    dev, ext = load(DEV), load(EXT)
    checks, dst, est = run_all(dev, ext)
    n, bad = check_hash_list(os.path.join(PKG, "environment", "generated-sql.sha256"), PKG)
    checks.append({"name": "44 generated SQL files match environment/generated-sql.sha256", "ok": n == 44 and not bad, "detail": f"{n - len(bad)} of {n} match; bad {bad}"})
    n, bad = check_hash_list(os.path.join(PKG, "results", "inputs-sf1.sha256"), ROOT)
    checks.append({"name": "SF 1 parquet inputs match results/inputs-sf1.sha256", "ok": n > 0 and not bad, "detail": f"{n - len(bad)} of {n} match; bad {bad}"})
    n, bad = check_hash_list(os.path.join(PKG, "environment", "inputs-sf0.1.sha256"), os.path.join(ROOT, "cache", "datasets", "tpch-duckdb"))
    checks.append({"name": "SF 0.1 parquet inputs match environment/inputs-sf0.1.sha256", "ok": n > 0 and not bad, "detail": f"{n - len(bad)} of {n} match; bad {bad}"})
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))["files"]
    sb = [p for p, h in seal.items() if sha(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files unchanged (results/freeze.json)", "ok": not sb, "detail": f"{len(seal) - len(sb)} of {len(seal)} match; changed {sb}"})
    prim = primary(None)
    ext_rec = json.load(open(os.path.join(PKG, "results", "extension-run.json")))
    ok = ext_rec.get("primary", {}).get("computed") is False and not prim["computable"] and not os.path.exists(os.path.join(PKG, "results", "primary.json"))
    checks.append({"name": "primary endpoint correctly reported as not computed", "ok": ok, "detail": prim["reason"]})
    sep = set(dst["speedup_by_query"]) >= set(est["speedup_by_query"])
    checks.append({"name": "split identity: 0.10.1 queries are a subset of the dev query set; dev is SF 0.1 only, extension SF 1 only", "ok": sep and dst["sf"] == 0.1 and est["sf"] == 1, "detail": f"dev sf {dst['sf']}, ext sf {est['sf']}"})
    ct = corrupt_tests(dev, ext)
    inputs = {DEV: sha(os.path.join(PKG, DEV)), EXT: sha(os.path.join(PKG, EXT)),
              "results/extension-run.json": sha(os.path.join(PKG, "results", "extension-run.json")),
              "PROTOCOL.md": sha(os.path.join(PKG, "PROTOCOL.md"))}
    rec = {"validator": "validate/validate_results.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ct),
           "checks": checks, "corruption_tests": ct,
           "recomputed": {"primary_endpoint": None, "primary": prim, "dev_slice": dst, "extension_0.10.1_partial": est}}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed_checks": [c["name"] + ": " + c["detail"] for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in ct if not t["rejected"]]}, indent=1))


if __name__ == "__main__":
    main()
