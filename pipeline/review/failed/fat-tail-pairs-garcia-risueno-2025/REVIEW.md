# Pairs Trading with Monte Carlo Thresholds and Fat-Tailed Spread Residuals (`fat-tail-pairs-garcia-risueno-2025`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: The Effect of Fat Tails on Rules for Optimal Pairs Trading: Performance Implications of Regime Switching with Poisson Events (Pablo García‐Risueño, Eduardo Ortas, José Mariano Moneva Abadía, 2025). https://doi.org/10.3390/ijfs13020096
- Found by: openalex (`doi:10.3390/ijfs13020096`); text used: full text (https://www.mdpi.com/2227-7072/13/2/96/pdf?version=1749034467), read in memory, references and proofs removed (8,875 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests out of sample a pairs-trading rule on named stock pairs, using only daily prices. Nine of its stock pairs can be built (one European pair and the pair containing EQR lack usable data), though several settings the paper leaves open have to be our choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data Description); our own choice: Dropping the European materials pair and the ESS/EQR pair for lack of data; the A/B order is taken from the fitting tables.
- Rule 2: found in the paper (Section 4.3, Out-of-Sample Calculations); our own choice: Calendar quarters and 1,260 sessions as 5 years.
- Rule 3: found in the paper (Section 3.1.1); our own choice: S&P 500 as the single factor, ^IRX as the risk-free rate, and the 5-year estimation window for betas.
- Rule 4: found in the paper (Section 3.1.1, after Equation (7)); our own choice: No new positions when phi is outside (0, 1).
- Rule 5: found in the paper (Section 4.1, Table 8 discussion); our own choice: Using only this distribution.
- Rule 6: found in the paper (Section 4.3); our own choice: Path length of 504 sessions and a fixed seed.
- Rule 7: found in the paper (Section 4.2.2); our own choice: Search grid and separate optimisation of each side.
- Rule 8: found in the paper (Section 3.3, Performance Measures); our own choice: Closing open trades at the end of each path and applying the cost proxy per session held.
- Rule 9: found in the paper (Section 4.3); our own choice: The 2 standard deviation multiple.
- Rule 10: found in the paper (Section 3.1.1)
- Rule 11: found in the paper (Section 4.3); our own choice: Measuring p and q from the signal-day spread.
- Rule 12: found in the paper (Section 4.3); our own choice: Open positions keep their entry parameters.
- Rule 13: found in the paper (Section 4.3); our own choice: Equal capital per pair and the proportional scaling to the gross limit.

## Notes from extraction to coding
Non-central t using only numpy and math: T = (Z + nc) / sqrt(V/df), with V ~ chi-square(df). The density is f(x) = integral over v of phi(x*sqrt(v/df) - nc) * sqrt(v/df) * chi2_pdf(v; df) dv. Evaluate it by fixed quadrature, for example on a log-spaced v grid, using math.lgamma. Then scale as f((u - loc)/scale)/scale.

Maximise the likelihood with a small hand-written Nelder-Mead. Start at loc=0, scale=0.75*std(u), nc=0, df=4. Bound df to [1.5, 50] and scale > 0.

Simulate with numpy.random.default_rng using a fixed seed per pair and quarter: (standard_normal + nc) / sqrt(chisquare(df)/df).

Speed: build the 20,000 x 504 path matrix once per pair and quarter (float32 is enough). For each side and each (e, p), step through the 504 days with vectorised state arrays (in position, entry value, entry day), or use a faster first-passage method that gives the same result. Cache the calibration by (pair, quarter).

The simulated entry value is the spread on the day the entry threshold is first met. p and q are measured from it, as in live trading. A path cannot exit and re-enter on the same day.

A combination with no trades, or zero semi-deviation, is skipped. If every combination has SR' <= 0, open nothing on that side that quarter.

For the profit check on take-profit, use sign * ((P_A/P_A_entry - 1) - gamma*(P_B/P_B_entry - 1)) > 0. Here sign is +1 for a long spread, and entry prices are the engine's fill prices.

Keep per-pair state (side, gamma, signal-day spread, p, q, entry date). Because gamma is fixed at entry, recompute the open position's spread with that gamma. After an exit, a new entry in the same pair may be signalled from the next session.

^GSPC and ^IRX always have weight 0. Forward-fill missing ^IRX values.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fat-tail-pairs-garcia-risueno-2025 --match yes` (or `--match no --note "..."`)
