# State-Space Pairs Trading on Related G10 Currencies (`ssm-pairs-fx-zhang-2021`)

- Outcome: **failed** on 2026-12-31 (AI-generated, unverified)
- Paper: Pairs trading with general state space models (Zhang Guang, 2021). https://doi.org/10.1080/14697688.2021.1890806
- Found by: openalex (`doi:10.1080/14697688.2021.1890806#state-space-pairs-trading-on-g10-currencies`); text used: full text (https://arxiv.org/pdf/2005.09794), read in memory, references and proofs removed (4,739 characters)
- One of several strategies in this paper: State-space pairs trading on G10 currencies: Apply the same heteroskedastic state-space spread model, simulated bands and turn-back entry rule daily to related currency pairs: AUD_USD/NZD_USD, USD_NOK/USD_SEK and EUR_USD/GBP_USD.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests no currencies, but its own heteroskedastic state-space model with the turn-back entry rule (Model II with Strategy C) needs only daily prices and can be applied unchanged to related G10 currency pairs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.1815, annual return: 0.1626, annual vol: None
- Where: Table A9, Mean row, Model II + Strategy C: average out-of-sample result (2018 to January 2019) over 25 pairs of one large and one small US bank. These are stock pairs, not currencies; the paper reports no currency result.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2); our own choice: The currency pairs used and applying the rule to forex.
- Rule 2: found in the paper (Section 2)
- Rule 3: found in the paper (Section 3.1); our own choice: Closed-form moments and the initial state.
- Rule 4: found in the paper (Section 4.3, out-of-sample test); our own choice: 430-session window and yearly refit.
- Rule 5: found in the paper (Section 3.2)
- Rule 6: found in the paper (Section 3.4); our own choice: Band unit is the conditional standard deviation using the previous filtered spread.
- Rule 7: found in the paper (Section 3.5); our own choice: 2,000 paths, start at the mean, fixed seed and the cost conversion.
- Rule 8: found in the paper (Section 3.5); our own choice: Maximising cumulative return rather than Sharpe ratio.
- Rule 9: found in the paper (Section 3.4); our own choice: Requiring the spread to still be on the entry side of the mean.
- Rule 10: found in the paper (Section 3.4); our own choice: No re-entry on the exit day.
- Rule 11: found in the paper (Section 3.2); our own choice: Conversion of units to weights at entry prices.
- Rule 12: our own choice: Equal slices, gross exposure and when weights are changed.

## Notes from extraction to coding
Cache the fit and the chosen bands by (spread, calendar year). The estimation window is the 430 rows ending at the last session before 1 January of the decision date's year, so results do not depend on call order.

State is path-dependent. On each call, run the filter with the current year's parameters from the first row of the estimation window through the decision date, and replay the entry and exit state machine from flat over that whole path. This gives the current state and the entry date; use the prices on the entry date for the weights.

Return 'no change' when every spread's state (-1, 0, +1) equals what is currently held. Otherwise return the full weight vector.

Optimiser: write a small Nelder-Mead in numpy. Use transformed parameters to keep 0 < th1 < 0.999, th2 > 0, 0 <= th3 < 0.99 and s2 > 0. Start from gamma = OLS slope of A on B (with intercept a), th1 = 0.95, th0 = a*(1 - th1), th2 = var(diff of OLS residuals), th3 = 0.05, s2 = 0.1*th2. Restart once from the first solution to improve convergence. Parameter scales differ a lot (th2 and s2 are around 1e-5), so optimise them in logs.

Simulation: use np.random.default_rng(12345) and the same draws for every band value. Vectorise over paths and band values. A position still open at the end of a path is marked at the last x, with its cost charged. On ties, choose the larger |u| or |l|. If the recursion diverges, clip simulated x to C ± 50*sqrt(th2).

If a price is missing, keep the previous state.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ssm-pairs-fx-zhang-2021 --match yes` (or `--match no --note "..."`)
