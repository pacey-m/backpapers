# Volatility-Conditioned Robust Pairs Trading on Commodity Futures Spreads (`factor-commodity-spreads-binkert-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity (Balint Binkert, David Itkin, Paul Mangers Bastian, Josef Teichmann, 2026). https://doi.org/10.1111/mafi.70072
- Found by: openalex (`doi:10.1111/mafi.70072#factor-conditioned-commodity-futures-spreads`); text used: full text (https://arxiv.org/html/2512.24906), read in memory, references and proofs removed (38,514 characters)
- One of several strategies in this paper: Factor-conditioned commodity futures spreads: The same VIX-conditioned spread-reversion rule, traded daily on related commodity futures pairs: CL=F/BZ=F, ZC=F/ZW=F, ZS=F/ZM=F and LE=F/HE=F, using cumulative-return series built from the back-adjusted prices.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no VIX-conditioned rule, but it does give its own factor-conditioned spread strategy: a pairs trade whose factor is the spread's stochastic variance, with a closed-form position. That rule differs from the moving-level entry already in the library and can be applied to commodity futures pairs with daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.3.1); our own choice: the four commodity futures pairs and equal capital per pair
- Rule 2: found in the paper (Section 7.3.1, after eq. (102)); our own choice: log cumulative returns, rolling OLS hedge ratio, 631-session window, flat if h <= 0
- Rule 3: found in the paper (Section 7.3.4); our own choice: 21-session variance estimator
- Rule 4: found in the paper (Section 7.3.4); our own choice: standardisation of the spread and time unit; the paper uses rho = 0 only in its numerical example
- Rule 5: found in the paper (Section 7.3.4); our own choice: block-variance calibration, clipping of phi and cap on V
- Rule 6: found in the paper (Section 7.3.4, eq. (123)-(124))
- Rule 7: found in the paper (Section 7.3.1); our own choice: quarter-capital scaling per pair
- Rule 8: our own choice: gross exposure cap and daily rebalancing

## Notes from extraction to coding
Compute daily returns as price.pct_change() on the dates where both legs are present, then log1p. If any return is <= -1 or not finite, drop that date. The cumulative series is the cumsum of log returns, giving 631 points and 630 changes. The regression residual has mean zero by construction. Block 30 ends today. The y_(k-1) to y_k regression has 29 observations and includes an intercept. Use ddof=1 for s and V. If vbar, s, y or V is zero or not finite, set the pair to zero weight. Do not floor y; the per-pair cap limits extreme values. Return weights for all eight tickers on every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-commodity-spreads-binkert-2026 --match yes` (or `--match no --note "..."`)
