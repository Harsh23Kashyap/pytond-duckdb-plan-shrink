# Website

Static site for the PyTond plan shrink study. `npm ci && npm run build` writes dist/ (index.html, 404.html, data.json); `build/project_data.py` builds data.json from the validated results and `npm run check` compares it back. `tools/check_export.py <file>` checks an exported comparison sheet. Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
