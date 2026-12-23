# Investor Boycott Beta Long-Short on S&P 500 Stocks (`boycott-beta-ls-sp500-luo-2017`)

- Outcome: **failed** on 2026-12-23 (AI-generated, unverified)
- Paper: Social Screens and Systematic Investor Boycott Risk (Hang Luo, Ronald J. Balvers, 2017). https://doi.org/10.1017/s0022109016000910
- Found by: openalex (`doi:10.1017/s0022109016000910`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/890ABEB47947178A652D7ABD1E991C43/S0022109016000910a.pdf/div-class-title-social-screens-and-systematic-investor-boycott-risk-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's nonsin-stock test (Table 7) sorts stocks by their loading on a market-hedged sin-stock factor and goes long high loadings and short low loadings. That can be run on S&P 500 members with daily prices, using a small proxy basket of sin stocks to build the factor.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Regress each stock on [1, SPY return, factor] with np.linalg.lstsq, using aligned returns. A stock needs at least 250 non-missing observations in the window. Compute the factor by first computing the sin basket's daily mean return and then its SPY beta; take the beta from the same window. If fewer than 3 sin tickers have data, return no change. Quintile size is floor(N/5). Never assign weight to SPY or the sin tickers.

## Validation
- Code attempts: 4 (passed on the first try: no)
- Attempt 1 failed: data_coverage: ['MO', 'PM', 'STZ', 'TAP'] are SP500 members; the index already includes them, so list only tickers outside it (e.g. SPY)
- Attempt 2 failed: universe_matches_instruments: Strategy.universe and meta.instruments differ: only in code [], only in meta.json ['MO', 'PM', 'STZ', 'TAP']
- Attempt 3 failed: data_coverage: ['MO', 'PM', 'STZ', 'TAP'] are SP500 members; the index already includes them, so list only tickers outside it (e.g. SPY)
- Attempt 4 failed: universe_matches_instruments: Strategy.universe and meta.instruments differ: only in code [], only in meta.json ['MO', 'PM', 'STZ', 'TAP']

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review boycott-beta-ls-sp500-luo-2017 --match yes` (or `--match no --note "..."`)
