# Machine-Learning Composite of 240 Anomalies, Global Long-Short (`ml-anomaly-composite-azevedo-2023`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Stock Market Anomalies and Machine Learning Across the Globe (Vitor Azevedo, Georg Sebastian Kaiser, Sebastian Müller, Sebastian Müller, 2023). https://doi.org/10.1057/s41260-023-00318-z
- Found by: openalex (`doi:10.1057/s41260-023-00318-z`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1057/s41260-023-00318-z.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy ranks stocks worldwide on machine-learning forecasts built from 240 anomaly signals, most of them accounting- or analyst-based, and the models need decades of training data. Neither the signals nor the training history can be supplied by free daily prices or the engine's 700-session window.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 2.48, annual return: 0.2962, annual vol: None
- Where: Table 3 Panel B, value-weighted, large FNN with percent-ranked target and static window, post-July 2003: Sharpe 2.4791, annualized return 29.62%.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ml-anomaly-composite-azevedo-2023 --match yes` (or `--match no --note "..."`)
