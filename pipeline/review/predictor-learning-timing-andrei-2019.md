# Return-Predictor Learning Position on SPY (long/short) (`predictor-learning-timing-andrei-2019`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Dynamic Attention Behavior Under Return Predictability (Daniel Andrei, Michael Hasler, 2019). https://doi.org/10.1287/mnsc.2019.3328
- Found by: openalex (`doi:10.1287/mnsc.2019.3328`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a learning investor whose risky position follows a predictive regression of stock returns, so I implemented a price-only predictive-regression timing rule on SPY with a mean-variance position (low confidence).

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 300 valid regression pairs exist, hold 0. If t is NaN or the regression is degenerate, hold 0. Weights are clipped to [-1, 1].

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review predictor-learning-timing-andrei-2019 --match yes` (or `--match no --note "..."`)
