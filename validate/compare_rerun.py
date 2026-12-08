"""Compare the clean rerun of the dev slice with the first run and write results/rerun.json.

Rules from PROTOCOL.md "Rerun tolerance": same cohort, same verdict, R (geometric mean speedup)
within a factor of 1.1. Counts and operator counts are compared exactly; raw timings are excluded.
Standard library plus this folder only. Refuses to overwrite an existing results/rerun.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from validate_results import PKG, DEV, load, summarize  # noqa: E402

RERUN = "results/rerun-dev-sf0.1-duckdb1.4.1/progress.jsonl"
OUT = os.path.join(PKG, "results", "rerun.json")
EXACT = ["engine", "sf", "threads", "n_rows", "opt_agree", "unopt_agree", "both_agree", "opt_faster", "disagree", "ops"]


def compare(a, b):
    diffs = [f"{k}: first {a.get(k)!r} rerun {b.get(k)!r}" for k in EXACT if a.get(k) != b.get(k)]
    cohort_a = sorted(set(a["speedup_by_query"]) - set(a["disagree"]))
    cohort_b = sorted(set(b["speedup_by_query"]) - set(b["disagree"]))
    if cohort_a != cohort_b:
        diffs.append(f"cohort differs: first {cohort_a} rerun {cohort_b}")
    verdict_a, verdict_b = a["gm_speedup"] > 1, b["gm_speedup"] > 1
    if verdict_a != verdict_b:
        diffs.append(f"verdict (optimized faster in GM) differs: {verdict_a} vs {verdict_b}")
    ratio = b["gm_speedup"] / a["gm_speedup"]
    if not (1 / 1.1 <= ratio <= 1.1):
        diffs.append(f"gm_speedup ratio {ratio:.3f} outside [1/1.1, 1.1]")
    return diffs, ratio, cohort_a


def main():
    if os.path.exists(OUT):
        sys.exit("results/rerun.json exists; the first rerun record is never edited")
    (ma, ra), (mb, rb) = load(DEV), load(RERUN)
    a, pa = summarize(ma, ra, True)
    b, pb = summarize(mb, rb, True)
    if pa or pb:
        diffs, ratio, cohort = [f"first run: {p}" for p in pa] + [f"rerun: {p}" for p in pb], None, None
    else:
        diffs, ratio, cohort = compare(a, b)
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment/ddb1 venv (duckdb 1.4.1, python 3.11.15), no new build; "
                       "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX pointed at an empty path, UV_NO_CACHE=1, PIP_NO_CACHE_DIR=1",
        "scope": "development slice, SF 0.1, 22 TPC-H queries, opt and unopt PyTond SQL plus the pandas control. "
                 "The sealed SF 1 two-engine extension is not rerun because its first run never completed (AMENDMENT-3.md).",
        "first_run": DEV, "rerun": RERUN,
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONPYCACHEPREFIX=/tmp/study255-no-pycache-unused UV_NO_CACHE=1 PIP_NO_CACHE_DIR=1 environment/ddb1/.venv/bin/python -B "
            "scripts/run_baseline.py 0.1 results/rerun-dev-sf0.1-duckdb1.4.1",
            "python3 -B validate/compare_rerun.py",
        ],
        "compared": EXACT + ["cohort", "verdict", "gm_speedup (tolerance)"],
        "excluded_fields": ["pandas_ms", "unopt_ms", "opt_ms", "per-query speedups (timing derived)"],
        "tolerances": {"gm_speedup": "rerun / first within [1/1.1, 1.1]"},
        "first": {k: a[k] for k in ("opt_agree", "unopt_agree", "both_agree", "opt_faster", "gm_speedup", "gm_opt_over_pandas")} if a else None,
        "rerun_values": {k: b[k] for k in ("opt_agree", "unopt_agree", "both_agree", "opt_faster", "gm_speedup", "gm_opt_over_pandas")} if b else None,
        "gm_ratio": round(ratio, 4) if ratio else None,
        "cohort_size": len(cohort) if cohort else None,
        "matched": not diffs,
        "differences": diffs,
    }
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "gm_ratio": rec["gm_ratio"], "differences": diffs}))


if __name__ == "__main__":
    main()
