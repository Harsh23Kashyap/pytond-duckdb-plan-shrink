# Feasibility

## Tools and versions (actually installed)
- uv 0.11.31 (Homebrew), shared cache at cache/uv (UV_CACHE_DIR).
- environment/ddb1: Python 3.11.15, duckdb 1.4.1, pandas 2.2.3, numpy 1.25.2, pytest 9.2.0. Lockfile environment/ddb1/uv.lock (13 packages). Installed offline from the shared cache.
- environment/ddb010: Python 3.11, duckdb 0.10.1, same other pins. pyproject.toml written; NOT locked and NOT installed. On 6 Dec the PyPI index (pypi.org/simple) timed out after 20 s and files.pythonhosted.org returned 0 bytes in 15 s, and no duckdb 0.10.1 wheel or index entry for Python 3.11 is in the shared cache.

## Change from the first plan
The first lock attempt pinned Python 3.10 with pandas 2.2.0 and duckdb 0.10.1 / 1.4.2, as in the README. Both downloads timed out. The pins were moved to the versions present in the shared cache (Python 3.11, pandas 2.2.3, duckdb 1.4.1), keeping numpy 1.25.2 from the paper. Both environments use the same Python, pandas and numpy, so the only intended difference between them is duckdb.

## Install commands used
```
cd environment/ddb1
UV_CACHE_DIR=<workspace-root>/cache/uv uv lock --offline --python 3.11
UV_CACHE_DIR=<workspace-root>/cache/uv uv sync --offline --frozen --python 3.11
```

## Pinned inputs
- PyTond code: https://github.com/edin-dal/pytond at cf292729d4efe4baf076a9ef8ab3ac5009e1f0e6, in private/repos/pytond (no license).
- Generated SQL (44 files, 22 queries before and after optimization): sha256 in environment/generated-sql.sha256. The translator ran on Python 3.11.15; the README asks for 3.10.13 exactly, but all 44 files were produced without an error.
- TPC-H SF 0.1 parquet from duckdb 1.4.1's tpch extension: sha256 in environment/inputs-sf0.1.sha256, 29 MB in cache/datasets/tpch-duckdb/sf0.1.
- TPC-H SF 1 for the evaluation: not generated yet (unrun).

## Preflight results
- Translation: 44 of 44 SQL files written (results/translate-dev.log).
- tpch extension: loaded in duckdb 1.4.1 without a download.
- Dev-slice baseline at SF 0.1 on duckdb 1.4.1: 22 of 22 queries ran; see BASELINE_FIDELITY.md.
- Disk: package data under 30 MB; cache use 29 MB.
