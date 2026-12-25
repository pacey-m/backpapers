# Price-Characteristic Forecast Long-Short (S&P 500, Linear Ensemble) (`price-forecast-longshort-foley-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Reading the News Without Hindsight: NoLBERT Topics and the Cross-Section of Stock Returns (Kevin Foley, Jonathan Hartadi, Shivesh Prakash, Charishma Takkallapalli, Swapnil Vatsal, 2026). https://arxiv.org/abs/2610.22745
- Found by: arxiv (`arxiv:2610.22745#price-characteristic-forecast-long-short`); text used: arXiv HTML (https://arxiv.org/html/2610.22745), references and proofs removed (2,310 characters)
- One of several strategies in this paper: Price-characteristic forecast long-short: The paper's text-free benchmark: each month, forecast S&P 500 stocks' relative returns by combining linear models fitted on a rolling window of price characteristics (beta, idiosyncratic and 21-day volatility, maximum daily return, 12-1 month momentum, 21-day and 5-day reversal; market value is unavailable). Buy the top tenth and short the bottom tenth, with a hold-until-leaving-the-top-or-bottom-fifth buffer.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The text-free price benchmark uses only price characteristics, which can be computed for point-in-time S&P 500 members. It is a cross-sectional long-short signal that does not depend on the news data behind the paper's main strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.53, annual return: 0.077, annual vol: 0.145
- Where: Table 3 (monthly, test period 2022-2024), 'Price ensemble' row (Price · Ensemble): buffered equal-weighted long-short, net of 10 bps costs. It uses eight models and the 1,000 largest US stocks. The decile version without the buffer has a Sharpe ratio of 0.66.

## Notes from extraction to coding
History: a full 12-pair window needs about 253 + 12*21 = 505 sessions. Do not require that much to start: request up to about 520 sessions, use as many pairs (6 to 12) as have a non-empty cross-section, and trade from the first month-end with 6 pairs, so the backtest can begin in 2018.

Month-ends are the last session of each calendar month in the supplied history. The current decision date counts as a month-end. A month-end qualifies for training only if at least 100 stocks have the full 253 closes ending there and a close at the next month-end.

Do not forward-fill missing prices to make a stock eligible. Exclude SPY from all cross-sections.

Ridge: b = solve(X'X + n*lambda*I, X'y). OLS: use np.linalg.lstsq. Lasso: coordinate descent on the 7x7 Gram matrix X'X/n and X'y/n with soft thresholding, warm-started from the largest alpha downwards, tolerance 1e-9, at most 1000 sweeps.

If lasso sets every coefficient to zero, its forecasts are all tied and get the same average rank, which leaves the ordering to the other two models. Round forecasts to about 12 decimals before ranking so floating-point noise does not break ties.

Buffer state comes from the current positions (positive = long, negative = short). A stock that jumps from one extreme to the other switches legs. If a leg is empty, leave it at zero. Keep the sum of absolute weights no greater than 2 despite rounding, for example by scaling each leg by 0.99999. SPY's weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-forecast-longshort-foley-2026 --match yes` (or `--match no --note "..."`)
