# Machine-Learning Combination of 299 Stock Anomalies (Decile Long-Short) (`ml-anomalies-azevedo-2022`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Enhancing stock market anomalies with machine learning (Vitor Azevedo, Christopher Hoegner, 2022). https://doi.org/10.1007/s11156-022-01099-z
- Found by: openalex (`doi:10.1007/s11156-022-01099-z`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11156-022-01099-z.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy ranks stocks on predictions from machine-learning models fed with 299 anomaly characteristics, over half of them accounting-based, plus analyst-forecast and event data from CRSP, Compustat and I/B/E/S. Daily prices cannot supply these inputs, and the models need a long training history on them.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.01, annual return: 0.2225, annual vol: None
- Where: Table 3, value-weighted, out-of-sample 2003-2019, GBM trained on percent-ranked next-month return (Sharpe 1.0149, annualized return 22.25%).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ml-anomalies-azevedo-2022 --match yes` (or `--match no --note "..."`)
