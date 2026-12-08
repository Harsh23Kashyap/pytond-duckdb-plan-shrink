# Exposure ledger

What was seen before the seal.

- 6 Dec, development slice: TPC-H SF 0.1 (generated with duckdb 1.4.1), all 22 queries, duckdb 1.4.1 only. Seen: agreement with pandas per query, timings (5 warm-up, 5 timed) for pandas, unoptimized and optimized SQL, physical operator counts. Geometric mean optimized over unoptimized 13.9x; optimized over pandas 4.5x.
- Not seen: any SF 1 data or timing; any duckdb 0.10.1 result.
- The hypothesis in IDEAS.md (gain shrinks on the newer engine) was written before this run and is not changed after it.
- The evaluation reuses the same 22 query texts and the same generated SQL at a different scale factor, so the query set is exposed; the scale factor and the older engine are not.
- After the run, the newer engine in IDEAS.md and the scripts was relabelled from 1.4.2 to 1.4.1, because 1.4.2 could not be downloaded; the predicted direction was not changed.
