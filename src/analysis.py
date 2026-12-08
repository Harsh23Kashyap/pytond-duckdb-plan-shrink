"""Primary endpoint: paired per-query change in log speedup between two duckdb versions."""
import json
import math
import random
import statistics

MARGIN = math.log(1 / 0.9)


def load(path):
    meta, rows = None, {}
    with open(path) as f:
        for line in f:
            rec = json.loads(line)
            if "meta" in rec:
                meta = rec["meta"]
            else:
                rows[rec["query"]] = rec
    return meta, rows


def usable(rec):
    return bool(rec.get("unopt_agree")) and bool(rec.get("opt_agree")) and "unopt_ms" in rec and "opt_ms" in rec


def log_speedup(rec):
    return math.log(statistics.median(rec["unopt_ms"]) / statistics.median(rec["opt_ms"]))


def endpoint(old_rows, new_rows, n_boot=10000, seed=0):
    cohort = sorted(q for q in old_rows if q in new_rows and usable(old_rows[q]) and usable(new_rows[q]))
    d = [log_speedup(new_rows[q]) - log_speedup(old_rows[q]) for q in cohort]
    if len(d) < 2:
        return {"cohort": cohort, "n": len(d), "verdict": "inconclusive", "reason": "fewer than 2 paired queries"}
    rng = random.Random(seed)
    boots = sorted(statistics.fmean(rng.choice(d) for _ in d) for _ in range(n_boot))
    lo, hi = boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1]
    mean = statistics.fmean(d)
    if -MARGIN < lo and hi < MARGIN:
        verdict = "holds"
    elif hi < 0:
        verdict = "shrinks"
    elif lo > 0:
        verdict = "grows"
    else:
        verdict = "inconclusive"
    old_s = [log_speedup(old_rows[q]) for q in cohort]
    new_s = [log_speedup(new_rows[q]) for q in cohort]
    return {
        "cohort": cohort, "n": len(d),
        "gm_speedup_old": math.exp(statistics.fmean(old_s)), "gm_speedup_new": math.exp(statistics.fmean(new_s)),
        "ratio": math.exp(mean), "ratio_ci95": [math.exp(lo), math.exp(hi)],
        "discordant": sum((a > 0) != (b > 0) for a, b in zip(old_s, new_s)),
        "verdict": verdict,
    }
