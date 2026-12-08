# Amendment 2: interpreter for the run_all.py driver

Date: 6 Dec 2026, after a failed start and before any evaluation data existed.

What failed: the command in PROTOCOL.md's Unrun section, `python3 -m prt heavy -- python3 scripts/run_all.py`, ran at 00:51:41 and exited with code 1 at 00:51:46. The system python3 has no duckdb module, and run_all.py imports src/pytond_repro.py, which imports duckdb at module level. The driver stopped before its seal check, before any engine run and before any receipt. Log and exit code are kept in results/failed-attempt-2-extension/.

Change: launch the same driver with the newer engine's interpreter, environment/ddb1/.venv/bin/python. The driver only orchestrates; each engine's measurement still runs in its own subprocess through `uv run --frozen --project environment/<env>`, so the interpreter that measures each engine is unchanged. New command:

`cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/ddb1/.venv/bin/python ./scripts/run_all.py`

No sealed file was edited. Output directories results/eval-0.10.1/, results/eval-1.4.1/ and results/receipts/ did not exist before this run, so the rerun writes into new directories.
