# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots looked at: qa/screenshots/desktop-home.png, qa/screenshots/tablet-text-200.png, qa/screenshots/phone-text-250.png (3 of 13).

## Signs found and fixed
- Equal cards side by side: the three halves (paper, reproduction, extension) were three equal white cards. Fixed: the reproduction half is wider, and the unfinished extension sits on the page ground with only a hairline, so it reads as a lesser result.
- Page overflow at 250% text on phones: the title's long word pushed the page 37 px wide and the comparison select could exceed its column. Fixed with a smaller minimum title size and a capped select width.
- A visually hidden status line was flagged as text squeezed into a narrow column. Fixed: the status line is hidden once data loads.

## Signs checked and absent
- Surfaces and color: no gradients, glows, blobs or glass; one accent (petrol #00708a) used only for the optimized plan, the selected query and the export button.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, tabular Menlo figures in one format.
- Icons: none, no emoji.
- Copy: no greetings, exclamation marks, hype words or trailing periods on buttons; every change carries its reference (for example 13.9x over unoptimized SQL on the same engine).
- Components: one chart with two series and a muted grid; no badges; radius 4 to 8 px by size.
- Hero: asymmetric split with one real object (the saved q21 operator tally), one action link.

## Not fixed
- The enlarged-text screenshots are very tall (12648 px at 200%, 36323 px at 250%) and were too small to read when opened at full height. Their readability rests on the QA checks (no overflow, no squeezed column at 200% and 250%), not on my reading of them.
