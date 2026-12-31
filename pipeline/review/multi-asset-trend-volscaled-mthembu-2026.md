# Multi-Asset Trend with Volatility Scaling (`multi-asset-trend-volscaled-mthembu-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Six Remixed Anomalies, One Frozen Test: Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the Month Does Not (Sihlangu Mthembu, 2026). https://doi.org/10.5281/zenodo.24629009
- Found by: openalex (`doi:10.5281/zenodo.24629009#multi-asset-trend-with-volatility-scaling`); text used: full text (https://zenodo.org/records/24629010/files/Mthembu-2026-Six-Remixed-Anomalies.pdf), read in memory, references and proofs removed (2,882 characters)
- One of several strategies in this paper: Multi-Asset Trend with Volatility Scaling: Each of eight ETFs (SPY, EFA, EEM, IEF, TLT, GLD, DBC, VNQ) gets a 1/8 slice only when its past 6-month return beats cash, scaled to 10% volatility. Monthly rebalancing, without the no-trade band.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's sixth candidate is a long-or-cash trend rule on eight asset-class ETFs, and daily ETF prices are enough to test it. Its variant chosen on training years is a 6-month lookback with volatility scaling and no trading band.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.53, annual return: None, annual vol: None
- Where: Table 2, row 'Multi-asset trend + bands', holdout 2017-2026: chosen variant (lookback 6, volatility scaled, no band per Table 5), net of 0.05% one-way costs, in excess of cash. The training-years (2008-2016) Sharpe ratio is 0.63.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, 'Multi-asset trend'); our own choice: The specific tickers, and using BIL to measure the cash return.
- Rule 2: our own choice: Month-end rebalancing and execution timing.
- Rule 3: found in the paper (Section 2.2, 'Multi-asset trend'; Table 5 for the 6-month lookback); our own choice: Measuring the 6 months between month-end closes and using BIL as cash.
- Rule 4: found in the paper (Section 2.2, 'Multi-asset trend'); our own choice: Per-asset scaling, 63-session volatility window and no cap on the multiplier.
- Rule 5: found in the paper (Table 5, chosen variant); our own choice: Leaving idle slices in cash and the gross exposure limit of 2.

## Notes from extraction to coding
Universe includes BIL as a signal-only instrument (weight always 0). Take month-end closes as the last available close in each calendar month within the history passed in; the current decision date is the latest month-end, and the reference is the sixth month-end before it, so 7 month-end observations are needed. Use simple daily returns and the sample standard deviation (ddof=1) over the last 63 returns. If an ETF lacks the history or sigma is zero or NaN, give it weight 0. Do not add an extra one-day lag: the engine's next-close execution already separates the data from the trade.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review multi-asset-trend-volscaled-mthembu-2026 --match yes` (or `--match no --note "..."`)
