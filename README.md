# PyTond optimized SQL across two DuckDB versions

A study of PyTond (ICDE 2024, arXiv 2407.11616v1), which translates pandas programs into SQL. PyTond prints two SQL variants per query: optimized (its own rewrites) and unoptimized (the paper's Grizzly-style baseline).

## Question
Does the speedup of the optimized SQL over the unoptimized SQL on the 22 TPC-H queries change between DuckDB 0.10.1 and DuckDB 1.4.1? The sealed hypothesis was that it shrinks on 1.4.1.

## Finding
- Primary result: not computed, so the question is inconclusive. The sealed endpoint needs at least 20 queries that agree with pandas on both engines at scale factor 1. The DuckDB 0.10.1 process was killed (return code 137) after 2317.6 s with 6 of 22 queries written, and DuckDB 1.4.1 never ran at scale factor 1: 0 paired queries against a floor of 20.
- Control: the same 44 SQL files (22 queries, 2 variants), the same data files, the same Python, pandas and numpy, 1 thread, one machine, both engines back to back.
- Development slice (scale factor 0.1, DuckDB 1.4.1 only, run before the protocol was sealed): optimized SQL agreed with pandas on 22 of 22 queries, unoptimized SQL on 21 of 22. Optimized SQL was faster on 22 of 22, geometric mean 13.9x (clean rerun 13.230x, inside the sealed x1.1 tolerance). The paper reports 1.55x on DuckDB 0.9.1 at its own scale and hardware; the setups differ, so this does not test the paper's number.
- Query 21, unoptimized SQL: pandas returns 47 rows; the SQL returned 37 in the first run and 46 in the clean rerun. The clean rerun did not match on this count, so no fixed row count is claimed.
- Exploratory only, DuckDB 0.10.1, 6 of 22 queries: both variants agreed with pandas on 6 of 6; speedups 19.7x to 1975.8x, geometric mean 87.3x. Under the floor of 20 and with no 1.4.1 counterpart.

Details: FINDINGS.md, CLAIMS.md and claims.json.

## What was reproduced, extended and built
- Reproduced: translation of all 22 TPC-H queries (44 of 44 SQL files) and result agreement with pandas on DuckDB 1.4.1 at scale factor 0.1.
- Extended: a two-engine comparison at scale factor 1 under a sealed protocol (PROTOCOL.md, AMENDMENT-1.md to AMENDMENT-3.md). It failed and is kept as a failed run.
- Built: a static site (website/) that shows, per query, the physical operator counts of both plans, the timings and the pandas agreement, with a two-query comparison and an export.

## How to run
The PyTond translator has no license, so it is not included. Clone https://github.com/edin-dal/pytond at commit cf292729d4efe4baf076a9ef8ab3ac5009e1f0e6 into private/repos/pytond first.

```
cd environment/ddb1 && uv sync --frozen --python 3.11 && cd ../..
environment/ddb1/.venv/bin/python -m pytest tests
environment/ddb1/.venv/bin/python scripts/gen_data.py 0.1
python3 validate/validate_results.py "$(mktemp -d)/validation.json"
environment/ddb1/.venv/bin/python -B scripts/run_baseline.py 0.1 results/rerun-new
cd website && npm ci && npm run build && npm run check && npm run preview
```

The validator checks input hashes against data under a shared cache folder outside this tree; without it, the two input-hash checks report missing files. The preview server binds 127.0.0.1.

## Evidence labels
- Development slice: actual local execution, then clean rerun.
- Scale factor 1 two-engine run: actual local execution (failed run, kept). Primary endpoint: unrun.
- Recomputed counts and means: separately implemented local validation.
- Protocol: locally frozen. Website: locally QA checked, awaiting deployment.

## Limits
One arm64 machine, 1 thread, two DuckDB versions; nothing here covers DuckDB 0.9.1, which the paper used. The SQL comes from the released translator, which may differ from the paper's version. Scale factor 0.1 gives fixed overheads more weight than scale factor 1. DuckDB 0.10.1 rejects `EXPLAIN (FORMAT JSON)`, so the operator-count check cannot run there as written.

## Licenses and credits
Our code: MIT (LICENSE). PyTond: no license, not redistributed. Data, dependencies and design credits: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written with AI assistance and checked against the run records. Not affiliated with or endorsed by the PyTond authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
