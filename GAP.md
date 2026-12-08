# Gap

## Demonstrated
PyTond (ICDE 2024, arXiv 2407.11616v1) translates pandas and NumPy code in a decorated function into SQL through an IR called TondIR, then runs the SQL on a database engine. On the 22 TPC-H queries written in pandas, at scale factor 1, on one 4-core Intel laptop with DuckDB 0.9.1:
- all 22 of 22 queries translate (Section V);
- the SQL after the TondIR optimizations (O1 dead code elimination, O2 group and aggregate elimination, O3 self-join elimination, O4 rule inlining) runs a geometric mean 1.55x faster on DuckDB than the SQL before them, which the paper calls the Grizzly-simulated baseline (1 thread);
- PyTond on DuckDB runs a geometric mean 3.6x faster than pandas (1 thread), 8x on 4 threads.
Each timing is the mean of 5 runs after 5 warm-up runs, data loading excluded. No spread across runs is reported.

## Reproducible here
- The released code (commit cf29272, no license, kept in private/) emits two SQL files per query: before optimization and after all optimizations. O1 to O3 alone are not exposed as separate outputs, so only the end points (no TondIR optimization, all of O1 to O4) can be compared.
- TPC-H data can be generated locally with DuckDB's tpch extension; SF 0.01 for development and SF 1 for evaluation both fit in memory on this laptop.
- The README pins duckdb 0.10.1 rather than the paper's 0.9.1. The released code says it differs from the paper.
- The Hyper and LingoDB backends and the Kaggle workloads are out of scope.

## Weakness
The 1.55x gain from the TondIR optimizations is measured against one engine version. Several of the rewrites (dropping unused columns, inlining CTEs, removing redundant joins and aggregates) are also things a cost-based SQL optimizer may do itself. DuckDB has changed its CTE handling and its optimizer between 0.9 and the 1.x releases. The paper does not separate how much of the 1.55x is work the engine could not do on its own from work a newer engine now does anyway. With no run-to-run spread reported, a small speedup on individual queries also cannot be told apart from noise.

## Prior work
- The paper itself compares only against its own unoptimized output (Grizzly-simulated); it does not vary the engine version.
- Grizzly ("Putting pandas in a box", Hagedorn, Kläbe and Sattler, CIDR 2021, http://cidrdb.org/cidr2021/papers/cidr2021_paper07.pdf) and the IR design of PyTond were read only through the PyTond paper's related work section. No later work testing the version sensitivity of the optimization gain was searched (quick depth).

## Outcomes
- Useful: a paired, per-query measurement of the optimization speedup on two DuckDB versions with run-to-run spread, saying whether the gain shrinks, holds or grows on the newer engine.
- Tie: the geometric mean speedup ratio between versions sits inside the equivalence margin set in PROTOCOL.md.
- Failure: the translation or the pandas agreement check breaks on one of the versions for enough queries that the paired cohort drops below the size fixed in PROTOCOL.md.
