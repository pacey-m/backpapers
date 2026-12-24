# PEAD Proxy Conditioned on Low Event-Reaction Volatility (`pead-lowvol-eventday-proxy-cao-2011`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Earnings Volatility, Post–Earnings Announcement Drift, and Trading Frictions (Sean Shun Cao, Ganapathi S. Narayanamoorthy, 2011). https://doi.org/10.1111/j.1475-679x.2011.00425.x
- Found by: openalex (`doi:10.1111/j.1475-679x.2011.00425.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available and the true signal needs earnings surprises and earnings history, which free price data cannot supply. A loose price-only proxy is testable on S&P 500 stocks, using each quarter's largest abnormal one-day move as the announcement reaction. Confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Tickers with missing prices in the 252-session window should be dropped. Use simple daily returns. If the long or short leg has fewer than 5 names, hold cash. Keep SPY weight at 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pead-lowvol-eventday-proxy-cao-2011 --match yes` (or `--match no --note "..."`)
