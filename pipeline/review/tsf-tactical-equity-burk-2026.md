# Forecast-Band Limit Buying of Volatile Stocks with Time-Decaying Profit Targets (`tsf-tactical-equity-burk-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Tactical Equity Portfolio Management Using Temporal Structural Forecasting: A Five-Year Comparison with the S&P 500 and U.S. Mutual Funds and ETFs, 2021–2025 (Kevin Burk, 2026). https://doi.org/10.5281/zenodo.25692789
- Found by: openalex (`doi:10.5281/zenodo.25692789`); text used: full text (https://zenodo.org/records/25692790/files/TSF_Tactical_Equity_Portfolio_Management_V1_11.pdf), read in memory, references and proofs removed (1,766 characters), cut to the first 200,000 of 219,606 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. Every entry is a buy limit taken from the author's forecast bands, which depend on a library of 30 seasonal models that the paper says is proprietary, with the forecast construction left to another paper. A substitute forecast or band would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.2445, annual vol: None
- Where: Table 3.24 and abstract: median CAGR 2021-2025 of the 2,592 highest-volatility configurations in the lowest-beta universe (Beta_1). The paper reports Sortino ratios but no Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsf-tactical-equity-burk-2026 --match yes` (or `--match no --note "..."`)
