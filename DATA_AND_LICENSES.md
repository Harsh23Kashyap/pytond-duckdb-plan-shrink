# Data and licenses

- Our code (src/, scripts/, tests/, validate/, website/): MIT, see LICENSE.
- PyTond (https://github.com/edin-dal/pytond, commit cf292729d4efe4baf076a9ef8ab3ac5009e1f0e6): no license file. Used only from a private clone; not redistributed. The 44 generated SQL files are not included either; their sha256 values are in environment/generated-sql.sha256.
- PyTond paper (arXiv 2407.11616v1): arXiv non-exclusive license. Cited and summarised, not copied.
- TPC-H data: generated locally with DuckDB's tpch extension at scale factors 0.1 and 1; the parquet files are not included. Hashes: environment/inputs-sf0.1.sha256 and results/inputs-sf1.sha256. TPC-H is a TPC benchmark; results here are not audited TPC-H results.
- DuckDB (MIT), pandas (BSD-3-Clause), numpy (BSD-3-Clause), pytest (MIT): installed from PyPI at the versions in environment/ddb1/uv.lock and environment/ddb010/uv.lock.
- Vite (MIT) and TypeScript (Apache-2.0): site build only; versions in website/package-lock.json.
