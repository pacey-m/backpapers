# Low-Volatility Long-Short on S&P 500 Stocks (`lowvol-sp500-ls-cheung-2015`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Value, Size, Momentum, Dividend Yield, and Volatility in China’s A-Share Market (Christopher Cheung, George R. Hoguet, Sunny Ng, 2015). https://doi.org/10.3905/jpm.2015.41.5.057
- Found by: openalex (`doi:10.3905/jpm.2015.41.5.057#low-volatility-long-short-on-s-p-500-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Low-volatility long-short on S&P 500 stocks: Applies the paper's volatility factor to a different market. Monthly, rank S&P 500 members on trailing 12-month daily return volatility, go long the lowest fifth and short the highest fifth with equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The volatility factor needs only daily closes, so it can be tested as a long-short sort on point-in-time S&P 500 members. Only the abstract is available and the market differs from the paper's China A-shares, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Don't forward-fill missing prices: a stock with any NaN in its last 253 rows is ineligible. If the history has fewer than 253 rows or fewer than 5 stocks are eligible, return zero weights. Break volatility ties by ticker name so the result is deterministic. Stocks that leave the index or the selection get weight 0 at the next rebalance. Keep the sum of absolute weights at or below 2 despite floating-point rounding, for example by scaling by (1 - 1e-12).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lowvol-sp500-ls-cheung-2015 --match yes` (or `--match no --note "..."`)
