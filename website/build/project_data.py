"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import math
import statistics
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


RUN = "results/baseline-dev-sf0.1-duckdb1.4.1-run2/progress.jsonl"


def load_queries():
    """Per-query rows from the validated dev-slice record (the input behind claims C5, C6 and C9)."""
    rows = []
    for line in open(os.path.join(PKG, RUN)):
        rec = json.loads(line)
        if "query" not in rec:
            continue
        rows.append({
            "query": rec["query"],
            "opt_agree": rec["opt_agree"], "unopt_agree": rec["unopt_agree"],
            "opt_ms": round(statistics.median(rec["opt_ms"]), 2),
            "unopt_ms": round(statistics.median(rec["unopt_ms"]), 2),
            "pandas_ms": round(statistics.median(rec["pandas_ms"]), 2),
            "opt_ops": rec["opt_ops"], "unopt_ops": rec["unopt_ops"],
        })
    assert len(rows) == 22, len(rows)
    gm = math.exp(sum(math.log(r["unopt_ms"] / r["opt_ms"]) for r in rows) / len(rows))
    assert abs(gm - 13.912) < 0.01, gm  # claim C6, first run
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["queries"] = load_queries()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
