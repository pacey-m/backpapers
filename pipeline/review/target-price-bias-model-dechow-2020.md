# Predicted Bias in Analyst Target Price Implied Returns (`target-price-bias-model-dechow-2020`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Understanding the Determinants of Analyst Target Price Implied Returns (Patricia Dechow, Haifeng You, 2020). https://doi.org/10.2308/tar-2015-0265
- Found by: openalex (`doi:10.2308/tar-2015-0265`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is the predicted bias in analyst target-price implied returns, which needs analyst target prices, analyst forecasts and accounting data. No free daily price series can supply these, even approximately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review target-price-bias-model-dechow-2020 --match yes` (or `--match no --note "..."`)
