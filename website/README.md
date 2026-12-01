# website

The study's one-page site: the question, the paper's setting, the shuffled-target setting at 40%, a compare toggle, a slope chart of mean test RMSE, a 3-step playback and an evidence-card export.

- index.html, 404.html: static text and the error page.
- src/: the application view (main.ts, site.css), data loading with Retry, playback, stored preferences and the export.
- build/project_data.py: writes public/data.json from claims.json and the results files, and refuses any value that is not a display value of the claim it cites. build/check_projection.py compares the shown values back to claims.json, analysis.json and records.jsonl.
- tools/check_export.py <file>: checks an exported evidence card against the data and its provenance.
- UI-SPEC.md, palette.json, design-entry.json, UNSLOP_REVIEW.md: the design and its review.

Commands, from this folder: `npm ci`, `npm run build` (writes dist/), `npm run check`, `npm run preview` (127.0.0.1 only). Set SITE_BASE to the path the host serves the site under before building (default `./`).
