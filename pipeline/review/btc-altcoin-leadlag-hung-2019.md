# Bitcoin Lead-Lag into Altcoins (`btc-altcoin-leadlag-hung-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Return and volatility spillover across equity markets between China and Southeast Asian countries (Ngô Thái Hưng, 2019). https://doi.org/10.1108/jefas-10-2018-0106
- Found by: openalex (`doi:10.1108/jefas-10-2018-0106#bitcoin-lead-lag-into-altcoins`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/insight/content/doi/10.1108/JEFAS-10-2018-0106/full/pdf?title=return-and-volatility-spillover-across-equity-markets-between-china-and-southeast-asian-countries)
- One of several strategies in this paper: Bitcoin lead-lag into altcoins: The same leader-follower regression on crypto: BTC-USD's latest daily return (signal) and each coin's own return forecast ETH-USD, XRP-USD, LTC-USD and BCH-USD, held long or short by forecast sign and rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's leader-follower return regression can be moved to crypto, with Bitcoin as the leader and four large altcoins as followers, using only free daily closes. It is a distinct market from the equity version, and the result is a loose test of the paper's idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe includes BTC-USD (signal only, weight always 0). Build the returns without forward-filling missing prices (pct_change with fill_method=None). For each coin, form a frame with y = r_i, x1 = r_i.shift(2), x2 = r_BTC.shift(2), drop rows with any NaN, and take the last 365 rows. If fewer than 365 rows remain, the weight is 0. Solve with numpy.linalg.lstsq including an intercept. Today's predictors are r_i and r_BTC on the decision date; if either is NaN, the weight is 0. Return a full weight vector every day, not 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-altcoin-leadlag-hung-2019 --match yes` (or `--match no --note "..."`)
