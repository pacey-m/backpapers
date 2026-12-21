# Residual Reversal Long-Short on S&P 500 Stocks (`residual-reversal-ls-sp500-jansen-2021`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Anomalies in the China A-share market (Maarten Jansen, Laurens A. P. Swinkels, Weili Zhou, 2021). https://doi.org/10.1016/j.pacfin.2021.101607
- Found by: openalex (`doi:10.1016/j.pacfin.2021.101607#residual-reversal-long-short`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0927538X21001141/pdf)
- One of several strategies in this paper: Residual reversal long-short: Each month-end on S&P 500 members, regress the last 12 months of daily returns on the equal-weighted market return, sum the residuals of the latest month, go long the bottom decile and short the top decile, equal weighted, monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names a strong residual reversal effect. It can be built from daily closes of point-in-time S&P 500 members as a monthly long-short on the previous month's market-residual return, which is a different signal from the main entry's residual momentum.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 252 sessions of returns and a 21-session sum of residuals. Require no NaNs in the window for a stock to be included. The market is the mean of included stocks' returns. Decile size is floor(N/10), at least 1. Skip a rebalance if fewer than 50 stocks qualify.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review residual-reversal-ls-sp500-jansen-2021 --match yes` (or `--match no --note "..."`)
