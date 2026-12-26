# Long-Short 12-1 Month Momentum in S&P 500 Stocks (`sp500-momentum-cheung-2015`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Value, Size, Momentum, Dividend Yield, and Volatility in China’s A-Share Market (Christopher Cheung, George R. Hoguet, Sunny Ng, 2015). https://doi.org/10.3905/jpm.2015.41.5.057
- Found by: openalex (`doi:10.3905/jpm.2015.41.5.057#cross-sectional-momentum-on-s-p-500-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-sectional momentum on S&P 500 stocks: Applies the paper's momentum factor to a different market. Monthly, rank S&P 500 members on their return from 12 months ago to 1 month ago, go long the top fifth and short the bottom fifth with equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's momentum factor can be tested as a monthly long-short sort of point-in-time S&P 500 members using daily prices only. The details are our assumptions because only the abstract is available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last row of each calendar month in the history; the decision date is month-end t, so with month-end rows m[-1] = t, the signal is m[-2] / m[-13] - 1. Do not forward-fill missing prices across months. Restrict to the columns that are members on the decision date. Break ties deterministically (sort by signal, then ticker). Make sure floating-point rounding does not push gross exposure above 2 (for example, scale each side by 0.999999). If there are no positions to take, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sp500-momentum-cheung-2015 --match yes` (or `--match no --note "..."`)
