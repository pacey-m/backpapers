# Daily Growth-Value Rotation with a Cost-Based No-Trade Band (Russell 1000) (`bellman-band-daily-salotra-2026`)

- Outcome: **failed** on 2026-12-29 (AI-generated, unverified)
- Paper: Inertia or Reversal? Cost-Aware Optimization of Growth–Value Rotation with Exchange-Traded Funds (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/risks14110262
- Found by: openalex (`doi:10.3390/risks14110262#daily-growth-value-reversal-with-no-trade-band`); text used: full text (https://www.mdpi.com/2227-9091/14/11/262/pdf), read in memory, references and proofs removed (12,962 characters)
- One of several strategies in this paper: Daily growth-value reversal with no-trade band: A daily rule on IWF/IWD that switches toward the style that lagged over the previous day, i.e. it bets on negative persistence of the growth-value spread. It switches only when the spread exceeds a cost-based no-trade band; otherwise it keeps the current holding.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines this daily rule: a sign rule on the growth-value spread, filtered by a no-trade band from a signed Bellman equation and re-estimated at month ends. It is fully invested in IWF or IWD and needs only their daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.5, annual return: None, annual vol: None
- Where: Table 5, p. 16: Russell 1000, daily DP band rule, Sharpe ratio at 2 bps one-way cost, evaluation from 2 October 2006 to 25 September 2026, long-only IWF/IWD.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Eq. (2), p. 6)
- Rule 2: found in the paper (Table 5 caption, p. 16); our own choice: Estimation window length, minimum sample and ddof
- Rule 3: found in the paper (Section 4.2, p. 7)
- Rule 4: found in the paper (Section 5.4, p. 10)
- Rule 5: found in the paper (Section 5.4, p. 10)
- Rule 6: found in the paper (Section 1, p. 1)
- Rule 7: found in the paper (Section 4.2, p. 7)
- Rule 8: found in the paper (Section 4.1, p. 6)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules short -100% IWB against the style ETF and reset both legs monthly. The paper's daily band rule is fully invested and long-only in IWF or IWD, starting from a 50/50 mix; no data or engine limit forces a hedge. Rule should hold 100% IWD or IWF (50/50 until the first band crossing), with no IWB short. (the paper: "can a fully invested investor improve portfolio performance by moving between growth")

## Notes from extraction to coding
Use one bar per day and a single decision time, "close", so that fills occur at the next day's open. Spreads must be close-to-close returns including dividends; if the bars are not dividend-adjusted, use adjusted daily closes where the engine provides them. Compute the normal CDF with math.erf (np.vectorize). Cell edges are midpoints between grid points; the first cell runs from minus infinity and the last to plus infinity. H can be evaluated directly at the actual z using the same cell probabilities with mean rho*z, including when |z| > 5. Cache the solved D per month if convenient; the result must be the same without the cache. Infer the state from current positions: no positions means the first decision; both ETFs held means the initial 50/50 mix; a single ETF held is the current style. Do not rebalance the 50/50 mix. With a very small |rho|, H may never exceed 2*kappa, and then no switch happens. That is intended.

## Validation
- Code attempts: 4 (passed on the first try: no)
- Attempt 1 failed: data_coverage: no intraday data loaded: set APCA_API_KEY_ID / APCA_API_SECRET_KEY (README, 'Intraday data') so it can be downloaded
- Attempt 2 failed: data_coverage: no intraday data loaded: set APCA_API_KEY_ID / APCA_API_SECRET_KEY (README, 'Intraday data') so it can be downloaded
- Attempt 3 failed: data_coverage: no intraday data loaded: set APCA_API_KEY_ID / APCA_API_SECRET_KEY (README, 'Intraday data') so it can be downloaded
- Attempt 4 failed: data_coverage: no intraday data loaded: set APCA_API_KEY_ID / APCA_API_SECRET_KEY (README, 'Intraday data') so it can be downloaded

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bellman-band-daily-salotra-2026 --match yes` (or `--match no --note "..."`)
