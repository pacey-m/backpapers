# Volatility-Managed Momentum with a Two-Year Bear-Market Switch (`vm-mom-bear-switch-mthembu-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Six Remixed Anomalies, One Frozen Test: Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the Month Does Not (Sihlangu Mthembu, 2026). https://doi.org/10.5281/zenodo.24629009
- Found by: openalex (`doi:10.5281/zenodo.24629009`); text used: full text (https://zenodo.org/records/24629010/files/Mthembu-2026-Six-Remixed-Anomalies.pdf), read in memory, references and proofs removed (2,882 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The main strategy needs only a winners-minus-losers momentum portfolio, its own daily volatility and the market's two-year return, all computable from daily prices of S&P 500 members and SPY. The Fama-French momentum factor the paper trades is replaced by a proxy built from S&P 500 stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.56, annual return: 0.083, annual vol: 0.121
- Where: Table 3, row 'Both (the shortlisted strategy)', Holdout 2000-2026 (p. 5 area): Fama-French momentum factor, 126-day volatility, 12% target, cap 2, bear switch; net of 0.10% exposure-change cost, before the factor's own trading costs. Our positions are half this scale.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1 Pre-registration)
- Rule 2: found in the paper (Section 4 Putting it to work); our own choice: Score definition, S&P 500 universe, 30% cutoffs and equal weighting; the paper takes the factor from French's library.
- Rule 3: found in the paper (Section 2.3 Data); our own choice: Construction of the daily portfolio returns from month-end groups.
- Rule 4: found in the paper (Section 4 Putting it to work); our own choice: Mean squared return annualised with 252 days.
- Rule 5: found in the paper (Abstract); our own choice: SPY as the market proxy, measured on month-end closes.
- Rule 6: found in the paper (Section 2.2 Candidates, Volatility-managed momentum)
- Rule 7: found in the paper (Section 4 Putting it to work); our own choice: Halving the positions to fit the engine's gross limit.
- Rule 8: found in the paper (Section 4 Putting it to work)

## Notes from extraction to coding
Month-end closes are the last session of each calendar month in the price window; the current decision date counts as month-end m. The score at month-end m is P(m-1)/P(m-12) - 1. Rank only S&P 500 member columns, never SPY. A stock needs non-missing prices at m-12, m-1 and the formation month-end m; do not forward-fill across long gaps. Number in each group = floor(0.3 * number of eligible stocks).

For the 126-session history, form groups at each earlier month-end that covers part of the window, using only the data up to that month-end. Apply them from the following session through the next month-end. Ignore missing daily returns in the group averages. The window ends on the decision date.

The data start in 2016, which is enough for the first decision at the end of 2017. If fewer than 126 factor returns or fewer than 24 months of SPY history are available, or volatility is zero, hold nothing. The bear test is strictly negative (< 0). When in the bear state, return zero weights for every instrument, not 'no change'. Guard against floating-point gross exposure slightly above 2.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 510 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vm-mom-bear-switch-mthembu-2026 --match yes` (or `--match no --note "..."`)
