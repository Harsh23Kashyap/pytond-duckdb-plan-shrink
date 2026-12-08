# scripts

- translate.py: writes the 44 SQL files (22 queries, optimized and unoptimized).
- gen_data.py <sf>: generates TPC-H parquet files with DuckDB.
- run_baseline.py <sf> <out>: development slice on one engine.
- run_eval.py <sf> <version>: one engine of the sealed run.
- run_all.py: both engines back to back, then the analysis.
