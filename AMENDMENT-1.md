# Amendment 1: lockfile for the older engine

Date: 6 Dec 2026, before any SF 1 run and before any duckdb 0.10.1 run.

What changed: PROTOCOL.md listed the older engine's environment as unlocked because PyPI was unreachable at the seal. PyPI answered on 6 Dec, so `cd environment/ddb010 && uv lock --python 3.11 && uv sync --frozen --python 3.11` ran as the protocol's Unrun section says.

- environment/ddb010/uv.lock sha256: 3f2b7061fc4b0bbf89451aac64365a1018fa1ca27d23f71cf29a5a01b53bad12
- Installed: duckdb 0.10.1, pandas 2.2.3, numpy 1.25.2, Python 3.11.15.
- The 13 locked packages match environment/ddb1/uv.lock version for version, except duckdb (0.10.1 against 1.4.1).

No sealed file was edited. Methods, cohort rule, endpoint and verdict rules are unchanged.

Known gap carried from the seal: scripts/run_eval.py does not check that the running duckdb matches its label. scripts/run_all.py pairs each environment with its label, and every progress.jsonl records `meta.duckdb`, which the report checks against the label.
