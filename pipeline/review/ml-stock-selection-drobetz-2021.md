# Neural-Network Stock Selection from Price Signals (`ml-stock-selection-drobetz-2021`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Empirical asset pricing via machine learning: evidence from the European stock market (Wolfgang Drobetz, Tizian Otto, 2021). https://doi.org/10.1057/s41260-021-00237-x
- Found by: openalex (`doi:10.1057/s41260-021-00237-x`); text used: abstract only (open-access PDF: GET https://link.springer.com/content/pdf/10.1057/s41260-021-00237-x.pdf failed: HTTP Error 503: Backend is unhealthy)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper ranks stocks by machine-learning return forecasts, and it reports that price-trend signals are among the most important predictors, so a price-only neural-network version can be trained inside the price window on S&P 500 members. It is a loose proxy: the fundamental predictors and the European universe are not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the month-end index from the dates in the supplied price frame, treating the decision date as the latest month-end. Month 23 must exist: 24 month-end rows in total. Formation month s needs month-ends s-12 to s+1; for s = 11 months back this reaches month 23. If the 252-session window at the earliest formation months is slightly short because data starts in 2016, accept at least 240 sessions. Daily returns come from forward-filled closes (limit a few days); do not forward-fill a stock that has no price on the formation date. Rank with average ties, then map as 2*(rank-1)/(n-1)-1. Break forecast ties by ticker name. Initialise each network with np.random.default_rng(seed). The loss is the mean over observations of the squared error, plus 0.001 times the sum of squared weights. If fewer than 100 stocks are eligible at t, or fewer than 500 training observations exist, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ml-stock-selection-drobetz-2021 --match yes` (or `--match no --note "..."`)
