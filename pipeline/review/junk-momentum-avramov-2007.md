# Momentum in Low-Credit-Quality Stocks (Volatility Proxy) (`junk-momentum-avramov-2007`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Momentum and Credit Rating (Doron Avramov, Tarun Chordia, Gergana Jostova, Alexander Philipov, 2007). https://doi.org/10.1111/j.1540-6261.2007.01282.x
- Found by: openalex (`doi:10.2139/ssrn.739324`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is ordinary 6-month momentum restricted to low-grade firms. Credit ratings are not freely available, but high return volatility gives a rough price-only stand-in for low credit quality, so the idea can be tested as a loose proxy on S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month in the history (the decision date is the current month-end). For f = the month-end k months back (k = 0..5), use month-end closes at k+1 and k+7 months back, and the 252 daily returns ending on month-end k. Do not forward-fill missing prices when counting valid returns (use pct_change with fill_method=None). The junk group size is floor(eligible / 3) and each leg is floor(group / 5). Break ties deterministically, for example by ticker. If history is too short for a cohort, or a cohort has fewer than 5 stocks in its junk group, skip it and leave its 1/6 share uninvested.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review junk-momentum-avramov-2007 --match yes` (or `--match no --note "..."`)
