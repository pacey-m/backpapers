# Long-Short on Stock Exposure to the Variance Risk Premium (`vrp-beta-ls-sp500-bali-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Risk, Uncertainty, and Expected Returns (Turan G. Bali, Hao Zhou, 2016). https://doi.org/10.1017/s0022109016000417
- Found by: openalex (`doi:10.1017/s0022109016000417`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes sorting equity portfolios by their time-varying exposure to a variance-risk-premium (uncertainty) factor and going long high-exposure versus short low-exposure. A VRP proxy built from ^VIX and SPY, applied to point-in-time S&P 500 stocks, can test this with daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple returns for stocks and SPY and log returns for the realised variance. Align the ^VIX series to the stock dates, forward-filling single gaps. dVRP is the first difference of the daily VRP, so the first 21 days are NaN and should be dropped before the regression. Regress with numpy lstsq per stock. Require at least 200 valid observations. Quintile size is floor(N/5). Weights for ^VIX and SPY are 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vrp-beta-ls-sp500-bali-2016 --match yes` (or `--match no --note "..."`)
