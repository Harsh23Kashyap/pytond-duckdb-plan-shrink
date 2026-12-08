# Substance

## What an expert learns
On DuckDB 1.4.1 at TPC-H scale factor 0.1, PyTond's optimized SQL beat its unoptimized SQL on 22 of 22 queries by a geometric mean of 13.9x, far above the 1.55x the paper reports on 0.9.1, but the sealed two-version comparison at scale factor 1 produced 0 of the 20 paired queries it needs, so whether the gain moves with engine version is still open.

## Strongest objection
The 13.9x figure comes from a different engine version, a smaller scale factor (0.1, where fixed costs weigh more) and a different CPU than the paper, and it was measured before the protocol was sealed, so it cannot be read as a replication or a refutation of 1.55x; the only data on the older engine covers 6 of 22 queries from a run that was killed, and DuckDB 0.10.1 cannot produce the JSON plans the mechanism check needs.

## Auditor verdict
Accept, as an execution kit with the primary question open. All 13 of 13 claims trace to a results record, a log or a sealed document, and every number checked on the site and in the email sits in a claim's display_values. The substance is the 22-query reproduction on DuckDB 1.4.1 with a pandas control and a clean rerun (cohort 21 of 22, GM 13.230x against 13.912x, inside x1.1), plus the honest q21 non-match (37 then 46 rows against pandas' 47). The sealed primary endpoint has 0 of 20 paired queries, so the package claims no answer to the version question, and the site and email say so. Not parked as thin, because nothing is overstated; it would become thin if the inconclusive primary were later described as a result.
