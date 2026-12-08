# Amendment 3: the evaluation run failed on the older engine

Date: 6 Dec 2026. Records a failure and the correction it needs. The correction has not been run.

## What happened
Command (from AMENDMENT-2.md): `python3 -m prt heavy -- environment/ddb1/.venv/bin/python scripts/run_all.py`, started 00:54:05, finished 01:32:46 (+0530), driver exit code 1 ("0.10.1 failed, see receipt").

- The duckdb 0.10.1 subprocess ended with return code 137 (SIGKILL) after 2317.6 s, not by the driver's 3600 s timeout (`timed_out: false` in the receipt).
- It wrote 6 of 22 query records (q01 to q06) and was killed during q07. The duckdb 1.4.1 run never started, because run_all.py stops at the first failed engine. results/primary.json was not written.
- Who sent the kill was not verified. At the time of checking, the data volume had 8.2 GB free (98% used), the machine has 48 GB RAM, and the process peaked at about 8 GB RSS. A memory kill under low disk is a likely cause; it is not confirmed.
- Everything is kept in results/failed-attempt-3-extension/ (progress.jsonl, the gzip receipt, the driver log, exit code and timestamps). The directory was moved from results/eval-0.10.1/ and results/receipts/ so a corrected run can create fresh ones.

## Two problems the partial data shows
1. Run length. On 0.10.1 the unoptimized SQL took a median of 77.6 s (q01), 73.0 s (q02) and 48.6 s (q03) per execution, with 11 executions each. q01 to q06 used about 1080 s of SQL time alone. At that rate the 0.10.1 run would pass the sealed 3600 s per-engine timeout in scripts/run_all.py before q22.
2. Mechanism check. duckdb 0.10.1 rejects `EXPLAIN (FORMAT JSON)` ("Unimplemented explain type: FORMAT") for all 12 SQL files it reached, so the operator-count ratio, the protocol's mechanism check, cannot be computed on 0.10.1 as written.

## Correction (proposed, not run)
- Free disk above the 10 GB floor that `prt heavy` waits for.
- Add a new driver, scripts/run_all_v2.py, identical to run_all.py except for a per-engine timeout of 21600 s; sealed files stay unedited. Seal the new driver before use.
- Operator counts on 0.10.1: either count from the text EXPLAIN output in a new helper, sealed before the rerun, or report the mechanism check as not computable on 0.10.1. Decide before rerunning; do not decide after seeing timings.
- Rerun into new directories: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/ddb1/.venv/bin/python ./scripts/run_all_v2.py`

The cohort rule, endpoint, interval and verdict rules stay as sealed.
