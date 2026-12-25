# Idiosyncratic Volatility: Long Calm Stocks, Short Erratic Stocks (`idiovol-ang-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Cross-Section of Volatility and Expected Returns (Andrew Ang, Robert J. Hodrick, Yuhang Xing, Xiaoyan Zhang, 2006). https://doi.org/10.3386/w10852
- Found by: openalex (`doi:10.3386/w10852`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w10852)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The main signal, a stock's idiosyncratic volatility from a three-factor regression on one month of daily returns, can be computed from daily prices of S&P 500 members, with ETF spreads standing in for the size and value factors.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY, IWM, IWD and IWF are in the data as columns next to the stocks. Exclude them from the ranking (SPY is not an S&P 500 member, and neither are the others) and give them zero weight.

The window is the sessions of the decision date's calendar month plus the one preceding close. Do not forward-fill missing stock prices.

Solve all regressions at once with numpy.linalg.lstsq on the eligible return matrix.

Break ties by ticker name so the result is deterministic.

Gross exposure is exactly 2.0, so guard against floating-point sums slightly above 2, for example by scaling weights by 0.9999.

If fewer than 50 stocks are eligible, or any factor ETF return is missing, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review idiovol-ang-2006 --match yes` (or `--match no --note "..."`)
