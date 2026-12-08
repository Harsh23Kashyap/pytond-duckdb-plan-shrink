# Environment setup on a fresh machine

Needs uv (0.11 or later) and network access to PyPI. No Docker, no credentials.

1. Get the translator (unlicensed, private use only) at the pinned commit:
   `git clone https://github.com/edin-dal/pytond private/repos/pytond && git -C private/repos/pytond checkout cf292729d4efe4baf076a9ef8ab3ac5009e1f0e6`
2. Newer engine: `cd environment/ddb1 && uv sync --frozen --python 3.11`
3. Older engine: `cd environment/ddb010 && uv lock --python 3.11 && uv sync --frozen --python 3.11` (its lockfile does not exist yet; record its sha256 in an amendment before use).
4. Translate once: `environment/ddb1/.venv/bin/python scripts/translate.py` and compare against environment/generated-sql.sha256.
5. Data: `environment/ddb1/.venv/bin/python scripts/gen_data.py 0.1` (development) and `... gen_data.py 1` (evaluation). Files go to cache/datasets/tpch-duckdb/sf<sf>/; check SF 0.1 against environment/inputs-sf0.1.sha256.
6. Tests: `environment/ddb1/.venv/bin/python -m pytest tests -q`.
