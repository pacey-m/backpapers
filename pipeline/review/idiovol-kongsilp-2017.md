# Idiosyncratic Volatility Long-Short in S&P 500 Stocks (`idiovol-kongsilp-2017`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Volatility risk and stock return predictability on global financial crises (Worawuth Kongsilp, Cesário Mateus, 2017). https://doi.org/10.1108/cfri-04-2016-0021
- Found by: openalex (`doi:10.1108/cfri-04-2016-0021`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's best predictor, option-implied idiosyncratic volatility, needs options data. Its underlying idea, that idiosyncratic volatility forecasts the cross-section of stock returns, can still be tested with a price-based volatility measure on S&P 500 members, as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns from the last 22 closes without forward-filling missing prices; drop any stock with a missing value in that window. SPY returns use the same 21 sessions. The regression can be vectorised: beta = cov(stock, SPY) / var(SPY), residual = demeaned stock return minus beta times demeaned SPY return, standard deviation with ddof=1. Break ties by ticker name so the result is deterministic. If fewer than 50 stocks are eligible, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review idiovol-kongsilp-2017 --match yes` (or `--match no --note "..."`)
