# Crypto Pairs Trading with Simulated Optimal Thresholds (BTC/TRX, XRP/DOGE) (`crypto-pairs-mc-garcia-risueno-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Effect of Fat Tails on Rules for Optimal Pairs Trading: Performance Implications of Regime Switching with Poisson Events (Pablo García‐Risueño, Eduardo Ortas, José Mariano Moneva Abadía, 2025). https://doi.org/10.3390/ijfs13020096
- Found by: openalex (`doi:10.3390/ijfs13020096#cryptocurrency-pairs-trading-with-monte-carlo-thresholds`); text used: full text (https://www.mdpi.com/2227-7072/13/2/96/pdf?version=1749034467), read in memory, references and proofs removed (8,875 characters)
- One of several strategies in this paper: Cryptocurrency pairs trading with Monte Carlo thresholds: The same spread, quarterly recalibration on 5 years and simulation-optimised entry, profit-taking and stop rules, applied to the BTC-USD/TRX-USD and XRP-USD/DOGE-USD pairs with daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests out of sample a defined pairs trade on BTC-USD/TRX-USD and XRP-USD/DOGE-USD that needs only daily crypto closes. Several details that matter (the market factor behind the hedge ratio, the stop-loss size, the threshold grid) are not given in the text, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data Description); our own choice: keeping market holidays that fall on weekdays; pairs and A/B order taken from Table 10 because other tables differ
- Rule 2: found in the paper (Section 4.3); our own choice: calendar anchoring of the quarters on the 20th of February, May, August and November
- Rule 3: found in the paper (Section 3.1.1); our own choice: BTC-USD as market factor, zero risk-free rate, skipping non-positive gamma, re-estimating gamma each period
- Rule 4: found in the paper (Section 3.1.1); our own choice: skipping periods with phi outside 0 to 1
- Rule 5: found in the paper (Section 3.1.2); our own choice: choice of Johnson SU among the five distributions
- Rule 6: found in the paper (Section 4.3); our own choice: path length of 522 weekday steps and fixed seed
- Rule 7: found in the paper (Section 4.3); our own choice: stop distance of 2 standard deviations of the spread
- Rule 8: found in the paper (Section 4.2.2); our own choice: threshold grid, separate sides, 261 weekdays a year, no trade when the best mean is not positive
- Rule 9: found in the paper (Section 3.2); our own choice: one open trade per pair
- Rule 10: found in the paper (Section 4.3); our own choice: scaling k = min(0.5, 1/(1+gamma)) of NAV
- Rule 11: found in the paper (Section 3.2); our own choice: freezing gamma and distances at entry
- Rule 12: found in the paper (Section 4.3)
- Rule 13: found in the paper (Section 4.3); our own choice: counting two years as 522 weekdays
- Rule 14: our own choice: handling of recalibration with open trades, re-entry, rebalancing of open weights and cash

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules use every calendar day. The paper's data section, which also covers the cryptocurrencies, uses weekday observations only. Drop weekends from the beta, spread, AR(1) and residual fits and from entry and exit checks. Simulate in weekday steps, with the two-year horizon and annualisation counted accordingly. (the paper: "we focus on the daily time series (weekdays).")

## Notes from extraction to coding
The engine calls the function every calendar day. Filter the price history to weekdays (Monday to Friday) before any computation, and on Saturdays and Sundays return no change.

Calibrate once per pair and period and cache it. The calibration must depend only on weekday closes dated before the period start date. The first eligible period is the first one whose five-year window is fully covered by all four coins (start 2022-11-20, a Sunday, so its first decision is on Monday 2022-11-21). Before it, return zero weights. If a decision date falls inside a period, use that period's calibration.

Johnson SU: with y = (x - loc) / scale, pdf = b / (scale * sqrt(1 + y^2)) * normal_pdf(a + b * asinh(y)). Sample as x = loc + scale * sinh((Z - a) / b) with Z standard normal. Fit by minimising the mean negative log-likelihood with a small numpy Nelder-Mead or gradient descent, parameterising log(scale) and log(b). Start at loc = median, scale = std of residuals, a = 0, b = 1, and try a few other starts.

Simulation: 20,000 paths x 522 steps, float32, loop over steps with state arrays over the threshold combinations (in chunks if memory requires). Each side is simulated on its own. The simulated gain is the change in the spread only. A trade opens at the simulated spread of the step on which the entry condition is met, and exits are checked from the following step. If the semi-deviation is zero, skip that combination.

Live trading: s_in is the spread at the signal close. P_A_entry and P_B_entry are the engine's entry prices (next calendar day's close, which can be a Saturday). Freeze gamma, k, s_in, the distances and the side for each open trade. Count the holding period with np.busday_count from the entry date and close when it reaches 522.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-pairs-mc-garcia-risueno-2025 --match yes` (or `--match no --note "..."`)
