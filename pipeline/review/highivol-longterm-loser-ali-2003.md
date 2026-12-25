# Long-Term Losers minus Winners among High Arbitrage-Risk Stocks (`highivol-longterm-loser-ali-2003`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Arbitrage risk and the book-to-market anomaly (Ashiq Ali, Lee‐Seok Hwang, Mark A. Trombley, 2003). https://doi.org/10.1016/s0304-405x(03)00116-8
- Found by: openalex (`doi:10.1016/s0304-405x(03)00116-8#value-proxy-within-high-arbitrage-risk-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Value proxy within high arbitrage-risk stocks: Among the third of S&P 500 stocks with the highest 252-session market-model residual volatility, buy long-term losers and short long-term winners, using the return from 500 to 252 sessions ago as a price-only stand-in for book-to-market. Equal-weighted, dollar-neutral, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested variant needs only daily stock and market prices: residual volatility from a market model, and a long-term past return standing in for book-to-market. It can be run on point-in-time S&P 500 members, but it is a loose proxy for the paper's value effect.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
You need at least 501 rows of history (t back to t-500); if fewer are available, return all zero weights. Do not forward-fill missing closes before computing returns. Compute the regression per stock on its own valid days (the residual standard deviation may use ddof=1; only the ranking matters). Break ranking ties by ticker name so the result is deterministic. The universe columns change over time, so select only the current members given on the decision date and exclude SPY from the ranking even though it is in the price frame. Set names that drop out of the legs to weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review highivol-longterm-loser-ali-2003 --match yes` (or `--match no --note "..."`)
