"""Run the sealed evaluation on both duckdb environments, one gzip receipt each, then the analysis."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import analysis
import pytond_repro as R
from prt_shim import check_seal, open_new, run_with_receipt

SF = "1"
ENVS = (("ddb010", "0.10.1"), ("ddb1", "1.4.1"))

if check_seal(R.PKG):
    sys.exit(f"seal check failed: {check_seal(R.PKG)}")
for env, label in ENVS:
    cmd = ["uv", "run", "--frozen", "--project", os.path.join(R.PKG, "environment", env),
           "python", os.path.join(R.PKG, "scripts", "run_eval.py"), SF, label]
    r = run_with_receipt(cmd, os.path.join(R.PKG, "results", "receipts", f"eval-{label}.json.gz"), cwd=R.PKG, timeout=3600)
    if r["returncode"] != 0:
        sys.exit(f"{label} failed, see receipt")
_, old = analysis.load(os.path.join(R.PKG, "results", "eval-0.10.1", "progress.jsonl"))
_, new = analysis.load(os.path.join(R.PKG, "results", "eval-1.4.1", "progress.jsonl"))
with open_new(os.path.join(R.PKG, "results", "primary.json")) as f:
    json.dump(analysis.endpoint(old, new), f, indent=1)
