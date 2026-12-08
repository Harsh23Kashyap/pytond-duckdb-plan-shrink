# Findings

Study: does the speedup of PyTond's optimized SQL over its unoptimized SQL on TPC-H change between DuckDB 0.10.1 and DuckDB 1.4.1? Paper: PyTond, ICDE 2024, arXiv 2407.11616v1. Code: the released PyTond repository at commit cf29272, run on one Apple Silicon machine with 1 thread.

## Primary result: not computed, so the question is inconclusive

The sealed primary endpoint is the ratio of geometric mean speedups at TPC-H scale factor 1, over the queries whose SQL agrees with pandas on both engines. It needs at least 20 paired queries. The run produced 0 paired queries, so the endpoint was not computed and no verdict (shrinks, holds or grows) can be given. Label: actual local execution (failed run, kept).

- The DuckDB 0.10.1 process was killed (return code 137) after 2317.6 s, during query 7. It wrote 6 of 22 query records. Who sent the kill was not verified; the disk had 8.2 GB free at the time.
- DuckDB 1.4.1 never ran at scale factor 1, because the driver stops at the first failed engine.
- The record is results/extension-run.json; the failed run's files are kept in results/failed-attempt-3-extension/.

## Control beside it

The control is the same optimized and unoptimized SQL, the same data files and the same Python stack on both engines. On the 6 of 22 queries that DuckDB 0.10.1 reached at scale factor 1, both SQL variants agreed with the pandas reference on 6 of 6. Optimized SQL was faster on each, by 19.7x to 1975.8x, geometric mean 87.3x. This is exploratory only: 6 queries is under the floor of 20, and there is no DuckDB 1.4.1 counterpart to compare against.

## Development slice (before the protocol was sealed)

TPC-H scale factor 0.1, DuckDB 1.4.1 only, all 22 queries. Label: actual local execution, then clean rerun.

- Translation: 44 of 44 SQL files produced (22 queries, 2 variants each).
- Agreement with pandas: optimized SQL 22 of 22; unoptimized SQL 21 of 22. Query 21's unoptimized SQL disagrees: pandas returns 47 rows; the unoptimized SQL returned 37 rows in the first run and 46 in the clean rerun. The clean rerun did not match on this row count, so no fixed row count is claimed for it.
- Optimized SQL was faster than unoptimized SQL on 22 of 22 queries, geometric mean 13.9x (first run 13.912x, clean rerun 13.230x, ratio 0.951, inside the sealed x1.1 tolerance). The paper reports 1.55x over 22 queries on DuckDB 0.9.1 at its own scale and hardware. The setups differ in engine version, scale factor and CPU, so this is a difference in setup, not a test of the paper's number.
- Optimized SQL over pandas: geometric mean 4.5x (4.502x first run, 4.459x rerun) over 22 queries. The paper reports 3.6x.
- The ratio of physical operators, unoptimized plan over optimized plan, ranged from 2.4 (query 16, 80 against 33) to 49.2 (query 21, 3592 against 73) over 22 queries.

## What failed

- Attempt 1 of the evaluation exited before writing anything, because it was started for 0.10.1 from the 1.4.1 environment with no scale factor 1 data. The driver does not check the engine version against its label.
- Attempt 2 used a Python with no duckdb installed and exited in 5 s; AMENDMENT-2.md changed the interpreter.
- Attempt 3 is the killed run above.
- DuckDB 0.10.1 rejects `EXPLAIN (FORMAT JSON)` on all 12 SQL files it reached, so the protocol's mechanism check (operator-count ratio) cannot be computed on 0.10.1 as written.
- On 0.10.1 the unoptimized SQL took a median of 77.6 s (query 1), 73.0 s (query 2) and 48.6 s (query 3) per execution. At that rate the sealed 3600 s per-engine timeout would end the run before query 22 even without the kill.

## Limits

- One machine (arm64), 1 thread, two DuckDB versions. Nothing here speaks to DuckDB 0.9.1, the version the paper used.
- The SQL comes from the released translator, not necessarily the version used for the paper.
- The development slice is at scale factor 0.1, where fixed overheads weigh more than at scale factor 1.
- The pessimistic spread from the development slice (SD 0.987 of per-query log speedup) gives a 95% interval half-width of about x1.51 at 22 queries. A tie could only be declared if the observed spread were under about 0.25.
- The code has no license, so it is used only privately and nothing from it is copied into public files.

## Validation

A separate validator (standard library only, importing nothing from the study code) recomputed every count and geometric mean above from the raw records and passed 8 of 8 checks. It rejected 7 of 7 planted corruptions. Hashes matched for 44 of 44 SQL files, 8 of 8 scale factor 1 inputs, 8 of 8 scale factor 0.1 inputs and 13 of 13 sealed files. Label: separately implemented local validation.

## Unrun

- Free disk above the 10 GB floor, add and seal scripts/run_all_v2.py (per-engine timeout 21600 s), and decide the 0.10.1 operator-count method before seeing any timings (AMENDMENT-3.md). Then: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/ddb1/.venv/bin/python ./scripts/run_all_v2.py`
- A clean rerun of the scale factor 1 two-engine run, which needs the run above to finish first.
