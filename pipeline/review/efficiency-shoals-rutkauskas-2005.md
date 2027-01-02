# Next-Day Forecast Trading in Euro Exchange Rates and NYSE Stocks (`efficiency-shoals-rutkauskas-2005`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Currency and Stock Exchanges: on the Efficiency Shoals (Aleksandras Vytautas Rutkauskas, Laura Kaleininkaitė, 2005). https://doi.org/10.15388/ekon.2005.17411
- Found by: openalex (`doi:10.15388/ekon.2005.17411`); text used: full text (https://www.journals.vu.lt/ekonomika/article/download/17411/16577), read in memory, references and proofs removed (2,934 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests daily trading rules on currencies and NYSE stocks, but every signal comes from a forecasting system it never specifies. Choosing the regressors, lags and estimation window ourselves would create a different strategy.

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
      `python -m pipeline review efficiency-shoals-rutkauskas-2005 --match yes` (or `--match no --note "..."`)
