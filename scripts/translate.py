"""Run the PyTond translator once on the 22 TPC-H pandas queries; writes SQL into the private clone."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pytond_repro as R

sys.path.insert(0, R.PYTOND)
from benchmark.bench_1_datasets import data_context
from pytond.translator import python_to_sql

bench = os.path.join(R.PYTOND, "benchmark")
python_to_sql(bench_dir=bench, source="tpch.py", used_database="tpch", pytond_context=data_context, verbose=False)
digests = {}
for q in R.QUERIES:
    for suffix in ("", "_opt"):
        p = os.path.join(R.SQL_DIR, f"{q}{suffix}.sql")
        digests[f"{q}{suffix}.sql"] = hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
print(json.dumps({"translated": sum(v is not None for v in digests.values()), "expected": 44, "sha256": digests}, indent=1))
