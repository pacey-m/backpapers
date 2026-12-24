# Financial Ratio Stock Return Prediction, Colombo Stock Exchange (`financial-ratios-predictability-wijesundera-2016`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Predictability of stock returns using financial ratios: empirical evidence from Colombo stock exchange (A. A. V. I. Wijesundera, D. A. S. Weerasinghe, T. P. C. R. Krishna, Medhisha Gunawardena, H. Rangika Iroshani Peiris, 2016). https://doi.org/10.4038/kjm.v4i2.7500
- Found by: openalex (`doi:10.4038/kjm.v4i2.7500`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is built from accounting ratios (ROE, EPS, market-to-book) of Colombo Stock Exchange companies, and neither fundamentals nor Sri Lankan stock prices are available as free daily price series.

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
      `python -m pipeline review financial-ratios-predictability-wijesundera-2016 --match yes` (or `--match no --note "..."`)
