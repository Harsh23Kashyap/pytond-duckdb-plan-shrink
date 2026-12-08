# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package.

## C1
- Text: The sealed primary endpoint was not computed: the scale factor 1 run produced 0 paired queries against a floor of 20, so the result is inconclusive.
- Label: actual local execution
- Evidence: results/extension-run.json#/primary, results/dev-and-extension-validation.json#/recomputed/primary
- Display values: 1, 0, 20

## C2
- Text: The DuckDB 0.10.1 run was killed (return code 137) after 2317.6 s during query 7, having written 6 of 22 query records; DuckDB 1.4.1 never ran at scale factor 1.
- Label: actual local execution
- Evidence: results/extension-run.json#/status, AMENDMENT-3.md
- Display values: 0.10.1, 137, 2317.6, 7, 6, 22, 1.4.1, 1

## C3
- Text: On the 6 of 22 queries DuckDB 0.10.1 reached, both SQL variants agreed with pandas on 6 of 6, and optimized SQL was faster by 19.7x to 1975.8x, geometric mean 87.3x (exploratory only).
- Label: actual local execution
- Evidence: results/dev-and-extension-validation.json#/checks/1/detail
- Display values: 6, 22, 0.10.1, 19.7x, 1975.8x, 87.3x

## C4
- Text: On the development slice (scale factor 0.1, DuckDB 1.4.1), the translator produced 44 of 44 SQL files for 22 queries.
- Label: actual local execution
- Evidence: environment/generated-sql.sha256, results/dev-and-extension-validation.json#/checks/2/detail
- Display values: 0.1, 1.4.1, 44, 22

## C5
- Text: Optimized SQL agreed with pandas on 22 of 22 queries and unoptimized SQL on 21 of 22; query 21's unoptimized SQL returned 37 rows in the first run and 46 in the clean rerun against pandas' 47, so the clean rerun did not match on this row count.
- Label: clean rerun
- Evidence: results/dev-and-extension-validation.json#/checks/0/detail, results/rerun.json#/differences, results/rerun-disposition.json
- Display values: 22, 21, 37, 46, 47

## C6
- Text: Optimized SQL was faster than unoptimized SQL on 22 of 22 queries, geometric mean 13.9x (13.912x first run, 13.230x clean rerun, ratio 0.951, inside the x1.1 tolerance).
- Label: clean rerun
- Evidence: results/dev-and-extension-validation.json#/checks/0/detail, results/rerun.json#/rerun_values/gm_speedup, results/rerun.json#/gm_ratio
- Display values: 22, 13.9x, 13.912x, 13.230x, 0.951, x1.1

## C7
- Text: The paper reports 1.55x for the same comparison on DuckDB 0.9.1; engine version, scale factor and CPU all differ, so this is a difference in setup, not a test of the paper's number.
- Label: proposed
- Evidence: BASELINE_FIDELITY.md, SOURCES.md
- Display values: 1.55x, 0.9.1

## C8
- Text: Optimized SQL over pandas had a geometric mean of 4.5x over 22 queries (4.502x first run, 4.459x rerun); the paper reports 3.6x.
- Label: clean rerun
- Evidence: results/dev-and-extension-validation.json#/checks/0/detail, results/rerun.json#/rerun_values/gm_opt_over_pandas, BASELINE_FIDELITY.md
- Display values: 4.5x, 22, 4.502x, 4.459x, 3.6x

## C9
- Text: The ratio of physical operators, unoptimized plan over optimized plan, ranged from 2.4 (query 16, 80 against 33) to 49.2 (query 21, 3592 against 73) over 22 queries.
- Label: actual local execution
- Evidence: results/dev-summary.txt
- Display values: 2.4, 16, 80, 33, 49.2, 21, 3592, 73, 22

## C10
- Text: DuckDB 0.10.1 rejects EXPLAIN (FORMAT JSON) on all 12 SQL files it reached, so the mechanism check cannot be computed on 0.10.1 as written.
- Label: actual local execution
- Evidence: results/failed-attempt-3-extension/eval-0.10.1/progress.jsonl, AMENDMENT-3.md
- Display values: 0.10.1, 12

## C11
- Text: On 0.10.1 the unoptimized SQL took a median of 77.6 s, 73.0 s and 48.6 s per execution on queries 1 to 3, so the sealed 3600 s per-engine timeout would end the run before query 22.
- Label: actual local execution
- Evidence: AMENDMENT-3.md, results/failed-attempt-3-extension/eval-0.10.1/progress.jsonl
- Display values: 0.10.1, 77.6, 73.0, 48.6, 1, 3, 3600, 22

## C12
- Text: A separate validator recomputed every count and geometric mean from the raw records, passed 8 of 8 checks and rejected 7 of 7 planted corruptions.
- Label: separately implemented local validation
- Evidence: results/dev-and-extension-validation.json#/passed, results/dev-and-extension-validation.json#/checks, results/dev-and-extension-validation.json#/corruption_tests
- Display values: 8, 7

## C13
- Text: The two-engine run at scale factor 1 with a 21600 s per-engine timeout is unrun.
- Label: unrun
- Evidence: AMENDMENT-3.md
- Display values: 1, 21600
