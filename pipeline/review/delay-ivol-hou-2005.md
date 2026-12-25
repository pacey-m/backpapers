# Idiosyncratic Volatility Spread among Slow-to-React Stocks (`delay-ivol-hou-2005`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Market Frictions, Price Delay, and the Cross-Section of Expected Returns (Kewei Hou, Tobias J. Moskowitz, 2005). https://doi.org/10.1093/rfs/hhi023
- Found by: openalex (`doi:10.1093/rfs/hhi023#idiosyncratic-volatility-among-delayed-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Idiosyncratic volatility among delayed stocks: Within the fifth of S&P 500 stocks with the highest price delay (measured each June against SPY), go long the half with the higher market-model residual volatility and short the half with the lower, equal-weighted and rebalanced monthly. It tests the paper's claim that idiosyncratic risk is rewarded only among delayed firms.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Price delay and market-model residual volatility both come from daily prices of S&P 500 members and SPY. The residual-volatility spread within delayed stocks is a different signal from a sort on delay itself, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Formation year: the decision date's year if its month is 6 or later, else the previous year. For a June decision, the formation date is the decision date itself. Otherwise it is the last session in the history with month 6 of the formation year.
- Weekly closes: for each calendar Wednesday, take the last available session on or before it (for example reindex with forward fill on the session index). You need 57 weekly closes of SPY ending at the last Wednesday on or before the formation date, giving 56 returns (52 plus 4 lags). Stocks need the last 53 weekly closes, giving 52 returns.
- Do not forward-fill a stock's missing prices to manufacture returns. A stock with any missing value among its 53 weekly closes is ineligible.
- Skip stocks whose return variance is zero or whose unrestricted R2 is not positive.
- Solve all stocks at once with numpy least squares (one design matrix, many right-hand sides).
- Break ties by ticker name so the result is deterministic.
- SPY is not an index member for ranking. Exclude it from the cross-section unless it appears as a member column, which it should not.
- At most about 700 sessions of history are needed; the June window plus lags is under 560 sessions back from any decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review delay-ivol-hou-2005 --match yes` (or `--match no --note "..."`)
