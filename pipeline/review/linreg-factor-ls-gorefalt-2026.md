# Linear-Regression Factor Forecast: S&P 500 Decile Long/Short (`linreg-factor-ls-gorefalt-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Predicting Future Stock Returns Using Linear Regression (Olle Görefält, Gabriella Hogmalm, Ella Jansson, Elizabeth Nguyên, Vilgot Parsmo, Mingyuan Tom Xu, 2026). https://hdl.handle.net/2077/93820
- Found by: openalex (`title:predicting future stock returns using linear regression`); text used: full text (https://gupea.ub.gu.se/bitstreams/a051bec5-b619-425c-bedd-c6eaaf00220e/download), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The full paper shows that the model's inputs are 22 company factors, mostly built from Compustat accounts and CRSP volume and share counts, combined with FRED macro series. Daily prices cannot supply these, and a price-only subset of the factors would be a different strategy from the authors'.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.72, annual return: 0.04, annual vol: None
- Where: Table 8 (section 4.1): broad universe, interaction set, 9-month horizon, 10-year training window, Lasso; averages over 8 test periods, gross of transaction and short-selling costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review linreg-factor-ls-gorefalt-2026 --match yes` (or `--match no --note "..."`)
