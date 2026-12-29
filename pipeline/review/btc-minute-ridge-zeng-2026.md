# 15-Minute Bitcoin Return Forecast from One-Minute Candles (`btc-minute-ridge-zeng-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Statistically Detectable, Economically Small: A Pre-Registered Out-of-Sample Test of Minute-Level Bitcoin Return Predictability (Gaoshan Zeng, 2026). https://doi.org/10.5281/zenodo.24330978
- Found by: openalex (`doi:10.5281/zenodo.24330978`); text used: full text (https://zenodo.org/records/24330979/files/Zeng_2026_Statistically_Detectable_Economically_Small.pdf), read in memory, references and proofs removed (2,586 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The forecast needs Binance's per-minute number of trades and taker-buy volume, which our data does not hold, and it is fitted on an expanding history of millions of one-minute samples that the engine cannot supply. Dropping those inputs or shortening the training would test a different signal from the frozen one the authors evaluate.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.8, annual return: None, annual vol: None
- Where: Section 7.3, 'Gross economics': gross Sharpe ratio of the non-overlapping 15-minute rule, before all costs, in the historical analysis (2021-2025). The text does not state the threshold k for this figure.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-minute-ridge-zeng-2026 --match yes` (or `--match no --note "..."`)
