"""Development-slice baseline (before the seal): agreement with pandas and timings on one duckdb.

python run_baseline.py <sf> <out_dir>. Refuses to write into an existing out_dir.
"""
import json
import os
import platform
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import duckdb
import pytond_repro as R
from prt_shim import open_new

sf, out = sys.argv[1], sys.argv[2]
sf = float(sf) if "." in sf else int(sf)
os.makedirs(out, exist_ok=False)
con = R.connect(sf, threads=1)
fns = R.pandas_queries(R.frames(con))
meta = {"duckdb": duckdb.__version__, "python": platform.python_version(), "machine": platform.machine(), "sf": sf, "threads": 1}
with open_new(os.path.join(out, "progress.jsonl"), "x") as prog:
    prog.write(json.dumps({"meta": meta}) + "\n")
    for q in R.QUERIES:
        rec = {"query": q}
        try:
            ref = fns[q]()
            rec["pandas_ms"] = R.time_py(fns[q])
        except Exception as e:
            rec["pandas_error"] = repr(e)[:300]
            ref = None
        for opt in (False, True):
            k = "opt" if opt else "unopt"
            try:
                sql = R.read_sql(q, opt)
                got = con.execute(sql).df()
                rec[f"{k}_agree"], rec[f"{k}_why"] = R.agree(ref, got) if ref is not None else (None, "no reference")
                rec[f"{k}_ms"] = R.time_sql(con, sql)
                try:
                    rec[f"{k}_ops"] = R.operator_count(con, sql)
                except Exception as e:
                    rec[f"{k}_ops_error"] = repr(e)[:200]
            except Exception as e:
                rec[f"{k}_error"] = repr(e)[:300]
        prog.write(json.dumps(rec) + "\n")
        prog.flush()
        print(q, {k: v for k, v in rec.items() if k.endswith("agree") or k.endswith("error")})
