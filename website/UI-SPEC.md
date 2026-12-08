# UI spec: PyTond plan shrink study site

## Audience and job
A database or compilers researcher who knows SQL plans and has five minutes. The job: see what PyTond claims (optimized SQL from a Python program beats the unoptimized translation), see what we measured on a newer DuckDB, see that the version comparison we planned did not finish, and inspect any one of the 22 TPC-H queries with its plan sizes, agreement with pandas and timings.

## Visual direction from the research object
The object is a query plan before and after PyTond's IR-level optimizations. A plan is a count of physical operators. The page borrows the look of a printed EXPLAIN sheet: a warm paper ground, ink text, hairline rules, Menlo for query ids and figures. The one rich moment is the plan shrink rail: each query is a rail on a log operator-count axis, the unoptimized plan an open ink ring, the optimized plan a solid petrol dot, joined by a hairline. Everything else stays quiet.

## Type pairing
Avenir Next for headings, labels and controls; Palatino for running text; Menlo for query ids and figures, tabular. System stacks only, no web fonts. Headings at weight 500, sentence case, no tracked uppercase.

## Palette with contrast
Declared in palette.json, light and dark. Light: ink #1d2326 on paper #f7f6f2 (14.7:1), muted #4f5a5f (6.56:1), accent petrol #00708a (5.27:1 on paper, 5.7:1 on white sheet), warning rust #8a3b12 (7.73:1), hairline #6b767b (4.66:1, ui). Dark: #e6e9e8 on #13191b, accent #5cc6db (8.93:1). The accent marks only the optimized plan, the selected query and the primary button.

## Spacing
4px base, steps 4, 8, 12, 16, 24, 32, 48. One padding for sheets (24px, 16px on phones). Gaps inside a group smaller than gaps between groups.

## Layout archetype
Translation proof split. First screen: question, the paper's claim, our dev-slice result with denominators, the inconclusive primary and one saved query (q21, the largest shrink) drawn as two operator tallies, plus one action (open the query bench). Then the paper half beside our half, each under a heading that names its setting (paper: DuckDB 0.9.1, scale factor 1; ours: DuckDB 1.4.1, scale factor 0.1; and the unfinished DuckDB 0.10.1 run at scale factor 1). Then the single measured chart (plan shrink rail). Then the query bench: query list, evidence sheet, compare picker, export. Then closed disclosures for methods, limits, evidence and sources.

## Signature visualisation
Plan shrink rail, SVG, 22 rows, log x axis of operator count, ring for unoptimized, dot for optimized, hairline between. Query id in Menlo at the left. The selected query row gets the accent label and a light band. A step-through playback highlights each row in turn, 22 steps, user-started, pausable, stops on hidden tabs, and under reduced motion jumps straight to the last row with the Play control hidden.

## Control states
Buttons and list items: rest (hairline border), hover (paper darkens one step), focus (3px outline in currentColor), pressed or selected (aria-pressed true, accent left rule and accent text), disabled not used. Select element for the comparison query. All controls at least 44px.

## Motion
Only the step-through. No parallax, no entrance animations. Reduced motion shows the static chart.

## Copy tone
Plain, specific, with denominators. Every headline number is a claim's display value, rendered from data.json. Per-query figures in the bench come from the validated run record that backs claims C5, C6 and C9, and say so. No hype, no exclamation marks. The inconclusive primary is stated as it is.

## Redaction
The site shows no model-generated or scraped text: only query ids, counts and timings, so there is nothing to redact.

## References used
1. DuckDB's EXPLAIN text output: the plan-as-printout ground and Menlo figures.
2. Tufte's dot-dash and dumbbell plots: the ring-and-dot rail with a hairline, no bars.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent, no tracked uppercase labels, no glow, weights 400 and 500.
4. Printed TPC-H query listings: query ids q01 to q22 as the case list.
