# Weekly Sentiment (VIX Regime) Timing of Long Treasuries (`sentiment-tlt-weekly-perezdejuan-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Sentiment-Based Machine Learning Forecasting of U.S. 30-Year Treasury Bond Returns (Antonio Pérez de Juan, Raúl Gómez Martínez, María Luisa Medrano-García, Gabriel Cachón Rodríguez, 2026). https://doi.org/10.46661/revmetodoscuanteconempresa.733
- Found by: openalex (`doi:10.46661/revmetodoscuanteconempresa.733`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and its decision-tree and gradient-boosted models on proprietary sentiment indicators cannot be reproduced. A simple, interpretable price-based sentiment proxy (VIX regime) trading long or short 30-year Treasury exposure at a weekly frequency captures the core idea and can be tested.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.8, annual return: None, annual vol: None
- Where: Abstract: Sharpe of 1.8 and 88% cumulative return over the most recent 12 months for the Gradient Boosted Trees signal strategy; not the same specification as our VIX rule.

## Notes from extraction to coding
Weekly decision on the last session of each week. Needs at least 130 sessions of ^VIX history; hold no position (flat) until then. Weight sum of absolute values is at most 1.0. ^VIX weight must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sentiment-tlt-weekly-perezdejuan-2026 --match yes` (or `--match no --note "..."`)
