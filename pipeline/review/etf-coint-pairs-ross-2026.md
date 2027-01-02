# Walk-Forward Cointegration Pairs Trading in Liquid US ETFs (`etf-coint-pairs-ross-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Cost Viability and Cointegration Are Anti-Correlated in Liquid US ETF Pairs: A ground-truth-validated negative result for daily-frequency statistical arbitrage (Michael M. Ross, 2026). https://doi.org/10.5281/zenodo.22059836
- Found by: openalex (`doi:10.5281/zenodo.22059836`); text used: full text (https://zenodo.org/records/22059837/files/Cost_Viability_and_Cointegration.pdf), read in memory, references and proofs removed (2,417 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a complete walk-forward cointegration pairs-trading rule on US ETFs, names the pairs it traded and reports their results. It needs only adjusted daily closes of liquid ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.08, annual return: None, annual vol: None
- Where: Section 5.2 and Conclusion: median out-of-sample (2019-2026) walk-forward Sharpe of the single pairs that ever traded, at 2 bp per leg. It is not the Sharpe of the combined equal-weighted portfolio, which the paper does not report.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.2, p. 9-10; Table 7)
- Rule 2: found in the paper (Section 5.3, March 2020); our own choice: The paper uses the equal-weighted combination only for the crisis window; applying it to the whole backtest is ours, as is netting shared tickers.
- Rule 3: found in the paper (Section 2.1 Pipeline)
- Rule 4: found in the paper (Section 2.1 Pipeline); our own choice: Anchoring the first block at the start of 2019 and closing positions at each block's end.
- Rule 5: found in the paper (Section 2.1 Pipeline); our own choice: Not trading when the AR coefficient is outside 0 to 1.
- Rule 6: found in the paper (Section 2.1 Pipeline); our own choice: Maximum ADF lag and use of the 5% critical value instead of a p-value.
- Rule 7: found in the paper (Section 2.1 Pipeline); our own choice: No entry beyond |z| of 4, and re-entry allowed from the session after an exit.
- Rule 8: found in the paper (Section 2.1 Pipeline); our own choice: Sending new weights only when a position changes.

## Notes from extraction to coding
Keep the function deterministic and stateless. On each date, find the current block from the number of sessions since the first session of 2019 (block k covers sessions 126k to 126k+125). Fit on the 504 sessions before the block's first session, then replay the z path from the block start to the current date to get each pair's position. Compare the ten positions with those of the previous session and return 'no change' if all are equal. A block boundary that closes a position counts as a change.

Critical value: tau_crit = -3.33613 - 6.1101/T - 6.823/T**2 with T = 504. Reject no cointegration if tau < tau_crit.

ADF regression: dS_t = rho*S_(t-1) + sum over i=1..p of g_i*dS_(t-i) + error, with no constant. Choose p by AIC on a common sample (the one usable at the maximum lag, which is 18), then refit the chosen p on all usable observations, as statsmodels does. Use numpy lstsq.

The AR(1) for the OU parameters includes a constant. Use the residual variance divided by n (maximum likelihood).

Add pair weights per ticker (AGG, BND, SPAB and SCHZ appear in several pairs). Total gross exposure is at most 1. If a ticker is missing a price on a date, carry the pair's previous position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review etf-coint-pairs-ross-2026 --match yes` (or `--match no --note "..."`)
