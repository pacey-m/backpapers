# CNN Chart Images Predicting Overnight Stock Returns (`cnn-overnight-chart-schmerling-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Charting the Close: What CNNs Learn from Overnight Returns (Chad Schmerling, 2026). https://doi.org/10.2139/ssrn.7755459
- Found by: ssrn (`doi:10.2139/ssrn.7755459`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is the output of a chart-image convolutional network trained on decades of stock-level data. The part of the effect that survives also depends on closing bid and ask quotes. The engine cannot train or supply such a model from its 700-session price window, and free daily data has no quotes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cnn-overnight-chart-schmerling-2026 --match yes` (or `--match no --note "..."`)
