# Ideas

## Candidates
1. Engine-version sensitivity of the TondIR optimization gain. Run the before-optimization and after-optimization SQL for all 22 TPC-H queries on DuckDB 0.10.1 and on DuckDB 1.4.1, and compare the per-query speedup. Mechanism: if the newer engine already removes unused columns, inlines CTEs and drops redundant joins, the gap between the two SQL files should shrink.
2. Plan-level mechanism check. Count the physical operators DuckDB reports through EXPLAIN for the two SQL files per query and version. If the newer engine produces the same plan shape for both files, the timing gap should vanish on those queries.
3. Thread scaling without Hyper. Repeat the 1-thread versus 4-thread comparison against pandas on DuckDB only, to see whether the 3.6x to 8x growth holds on an Apple M-series CPU.
4. Result agreement stress test. Run the translated SQL at SF 0.01, 0.1 and 1 against pandas and count how many of 22 queries agree at each scale, to check whether agreement depends on data (ties in sort keys, empty groups).

## Novelty check
not searched (quick depth). The closest paper met in the reading is Grizzly (Hagedorn, Kläbe, Sattler, CIDR 2021), which the PyTond paper uses as the simulated baseline; it translates pandas-like code into SQL but, as read through the PyTond paper, does not test optimizer gains across engine versions.

## Chosen hypothesis
Candidate 1, with candidate 2 as the mechanism check.

Hypothesis: on DuckDB 1.4.1 the geometric mean speedup of PyTond's optimized SQL over its unoptimized SQL, over the 22 TPC-H queries at SF 1 on 1 thread, is smaller than on DuckDB 0.10.1, because the newer engine's own optimizer performs part of what TondIR's O1 to O4 rewrites do.

Outcomes that can be told apart:
- Shrinks: ratio of geometric mean speedups (1.4.1 over 0.10.1) below the lower equivalence bound, and the operator count gap between the two SQL files narrows on 1.4.1.
- Holds: ratio inside the equivalence margin.
- Grows: ratio above the upper bound, which would mean the newer engine benefits more from the TondIR rewrites.
