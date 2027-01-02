# WTI-Brent Spread Bollinger Bands with a Kalman-Filter Hedge Ratio (`wti-brent-spread-lubnau-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Spread trading strategies in the crude oil futures market (Thorben Manfred Lubnau, 2014). https://www.econstor.eu/bitstream/10419/96520/1/783913591.pdf
- Found by: openalex (`title:spread trading strategies in the crude oil futures market`); text used: full text (https://www.econstor.eu/bitstream/10419/96520/1/783913591.pdf), read in memory, references and proofs removed (5,770 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and back-tests a Bollinger-band mean-reversion rule on the WTI-Brent futures spread, and both futures are available. I describe the version the authors single out as best: Kalman filter with maximum-likelihood variances, a 20-day band and the first-defined exit at z = 0.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.899, annual return: None, annual vol: None
- Where: Table 5, MLE State Space Model, moving average 20, exit 0.0: mean Sharpe ratio over the 18 rolling five-year periods (starting 1992 to 2009), with the paper's 0.1% transaction fees.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: Expanding window over all available history, restricted to dates with both prices.
- Rule 2: found in the paper (Section 3, Dynamic Hedging Ratio for Mean-Reverting Strategies)
- Rule 3: found in the paper (Section 3, Dynamic Hedging Ratio, maximum likelihood paragraph); our own choice: Re-estimating on all data through each decision date.
- Rule 4: found in the paper (Section 3, Dynamic Hedging Ratio, after Eq. 6); our own choice: Filtered rather than predicted slope, taken from the run made on the decision date.
- Rule 5: found in the paper (Section 3, Mean-Reversion Trading Rules, Eq. 1); our own choice: Windows include the current day; sample standard deviation.
- Rule 6: found in the paper (Section 3, Mean-Reversion Trading Rules); our own choice: Thresholds are inclusive.
- Rule 7: found in the paper (Section 3, Mean-Reversion Trading Rules, exit values); our own choice: Same-day reversal when the opposite threshold is reached.
- Rule 8: found in the paper (Section 3, Transaction Costs); our own choice: Daily reset of both legs, WTI leg of 100% of NAV and gross cap of 2.
- Rule 9: found in the paper (Section 3, Mean-Reversion Trading Rules)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules freeze both weights from entry to exit ("our choice"). The paper says the Kalman model constantly updates the portfolio's hedge ratio and anticipates position adjustments for it. While a trade is open, the Brent leg should be reset daily to the current b2_t. (the paper: "to constantly update the hedge ratio of the portfolio")

## Notes from extraction to coding
Likelihood: maximise -0.5*sum(log Q_s) - 0.5*sum(e_s^2/Q_s), where e_s is the one-step forecast error and Q_s = x' (C_{s-1}+W) x + 0.0025, with x = [1, Brent_s]. A fast deterministic method is to run the 2x2 filter once, vectorised over a fixed log-spaced grid of (W11, W22) pairs (for example 0 plus about 25 values from 1e-8 to 10 for each), and take the pair with the highest cumulative log-likelihood through t. A local refinement is optional.

Use the Joseph form or explicit symmetrisation for the covariance update, because the 1e7 prior with a 0.0025 noise variance is numerically delicate.

p_s for all 20 days of the z-score comes from the same run, using the parameters chosen at t.

The filter is causal, so results per grid point can be cached across calls. Only do this if the past prices passed in are unchanged (back-adjusted levels may be re-anchored); otherwise recompute.

Skip dates with missing or non-positive prices. Wait for at least about 250 joint observations before the first signal.

Track the current position as long, short or flat. While it is held and no exit or reversal fires, return freshly computed target weights using that day's b2_t, Brent_t and WTI_t (not 'no change'). On an exit return zero weights. The first decision starts flat and enters only if |z| >= 2 that day. If the 20-day standard deviation is zero, keep the current direction (flat stays flat).

If b2_t is negative, apply the weight formula as written (both legs then have the same sign) and apply the gross cap to the absolute values.

Do not add transaction costs in the code.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review wti-brent-spread-lubnau-2014 --match yes` (or `--match no --note "..."`)
