# ETF Pairs Trading with Monthly Cointegration Screening and a VIX Regime Switch (`etf-pairs-vix-regime-chen-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Cointegration-based pairs trading: identifying and exploiting similar exchange-traded funds (Kezhong Chen, Constantinos Alexiou, 2025). https://doi.org/10.1057/s41260-025-00416-0
- Found by: openalex (`doi:10.1057/s41260-025-00416-0`); text used: full text (https://link.springer.com/content/pdf/10.1057/s41260-025-00416-0.pdf), read in memory, references and proofs removed (7,264 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests ETF pairs strategies that need only daily ETF closes and the VIX. The dynamic monthly-selection portfolio with a volatility-regime switch is the one defined most completely; the 30 fixed pairs leave open how a pair that fails the monthly test is treated, so they are listed as a separate strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.81, annual return: None, annual vol: None
- Where: Table 8, column 'Dynamic Pairs' (dynamic monthly selection with VIX regime switch, 2012 to mid-2024). The table's return and volatility figures are not clearly percentages of capital, so they are left out.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Construction of portfolio: dynamic monthly pair selection; Table 7); our own choice: Which ETF is the numerator of each ratio (list order).
- Rule 2: found in the paper (Construction of portfolio, monthly screening); our own choice: ADF specification: constant only, lags chosen by AIC up to 15.
- Rule 3: found in the paper (Construction of portfolio, monthly screening)
- Rule 4: found in the paper (Construction of portfolio, monthly screening); our own choice: Divisor n for the standard deviation follows the paper's earlier formula.
- Rule 5: found in the paper (Construction of portfolio, volatility-regime overlay); our own choice: The expanding window starts in 2015.
- Rule 6: found in the paper (Construction of portfolio, trade entries); our own choice: The regime on the entry day fixes the direction of the trade.
- Rule 7: found in the paper (Construction of portfolio, trade exits); our own choice: Treatment of open trades whose pair is no longer selected.
- Rule 8: found in the paper (Construction of portfolio, position sizing); our own choice: Gross exposure of 20% of NAV per open trade, capped at 100%.

## Notes from extraction to coding
State is path dependent and netted weights do not identify the pairs, so rebuild the list of open trades on each call by replaying all sessions from the first month that has 200 prior sessions up to today. Cache the monthly screens by month so the 190 ADF regressions are not repeated. The ADF test is written with numpy least squares: regress the change in the ratio on a constant, the lagged ratio and k lagged changes; choose k by AIC on a common sample, then re-estimate with that k on all usable observations. Use the t-statistic of the lagged ratio both for the threshold and for ranking; break ties by pair order in the universe list. Skip a pair whose 200-session window has missing prices or zero standard deviation.

Order within a day: first close trades with |z| < 0.75, then open new ones for selected pairs without an open trade. A pair closed today cannot reopen today, which follows automatically because |z| < 0.75. At most one open trade per pair. A jump from one side of the band to the other without |z| < 0.75 leaves the trade open.

Return new weights when the set of open trades differs from the previous session's, or when the portfolio holds nothing although trades are open (first decision date); otherwise return no change. When no trade is open, return all zeros. The prices used in the sizing formula are today's adjusted closes. ^VIX always has weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review etf-pairs-vix-regime-chen-2025 --match yes` (or `--match no --note "..."`)
