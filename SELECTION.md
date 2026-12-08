# Paper selection

Speed-first shortlist (2 candidates). The first candidate passes the feasibility gate and is chosen.

## Candidate 1: PyTond: Efficient Python Data Science on the Shoulders of Databases
- Venue and year: ICDE 2024. Open access: arXiv 2407.11616v1 (https://arxiv.org/abs/2407.11616).
- Authors: Hesam Shahrokhi, Amirali Kaboli, Mahdi Ghorbani, Amir Shaikhha (last author). All four list School of Informatics, University of Edinburgh in the arXiv source.
- Code: https://github.com/edin-dal/pytond at commit cf292729d4efe4baf076a9ef8ab3ac5009e1f0e6. No LICENSE file in the repository (checked by shallow clone). The code stays in private/ and the mechanism is reimplemented for anything public.
- Data: TPC-H generated data (TPC benchmark data, generated locally; DuckDB's tpch extension or tpch-dbgen). The Kaggle datasets (N3, N9) need a login and are out of scope.
- Feasibility gate:
  - Authorship: pass (professor is last author, Edinburgh affiliation).
  - Access: pass (arXiv PDF and source).
  - Artifact: pass with a caveat. Pure Python (pandas, numpy, duckdb via pip); README asks for Python 3.10.13, which uv can provide. Unlicensed, so private use only.
  - Data: pass for TPC-H at scale factor 0.1 or 1; fail for N3 and N9 (Kaggle login).
  - Compute fit: pass. Translating 22 TPC-H queries and running them on DuckDB at SF 0.1 is estimated at a few minutes on a laptop CPU, under 15 minutes per run including the pandas reference run.
  - Scale: the deterministic claim (all 22 TPC-H queries translate and match pandas output) does not depend on scale factor. The paper's headline numbers are wall-clock speedups (geometric mean 3.6x over pandas on DuckDB, 1 thread, SF 1); timing is not the primary target here.
- Substance scores: scientific value 22/30, centrality 22/25, headroom 14/20, scale invariance 12/15, application and fit 8/10. Total 78/100.

## Candidate 2: Compiling Structured Tensor Algebra
- Venue and year: OOPSLA 2023. Authors: M. Ghorbani, M. Huot, S. Hashemian, A. Shaikhha (from https://amirsh.github.io/).
- Code: https://github.com/edin-dal/structtensor at commit a4c52c2bc755944150ae3d5bdc2b3663c45e8f7f. No LICENSE file. Scala with sbt, and it emits C++ that must be compiled.
- Feasibility gate: fails the pip or npm preference (Scala toolchain plus a C++ compile step). Not scored further, since candidate 1 passed.

## Chosen paper
Chosen paper: PyTond (candidate 1). It is the first candidate that passes the gate with pip code and public data. The planned reproduction measures a deterministic quantity: per-query result agreement between PyTond's generated SQL on DuckDB and the pandas reference for the 22 TPC-H queries, plus the size of the generated SQL with and without the optimizations (O1 to O4). The timing figures are read but not the primary target.
