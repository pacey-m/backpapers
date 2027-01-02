# Natural Gas Futures Timing with a Two-Regime Markov-Switching Volatility Forecast (`natgas-regime-timing-delatorretorres-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Test of Using Markov-Switching GARCH Models in Oil and Natural Gas Trading (Oscar Valdemar De la Torre-Torres, Evaristo Galeana Figueroa, José Álvarez‐García, 2019). https://doi.org/10.3390/en13010129
- Found by: openalex (`doi:10.3390/en13010129#markov-switching-regime-timing-of-natural-gas`); text used: full text (https://www.mdpi.com/1996-1073/13/1/129/pdf?version=1577343848), read in memory, references and proofs removed (12,757 characters)
- One of several strategies in this paper: Markov-switching regime timing of natural gas: Same weekly two-regime Gaussian constant-variance rule on Henry Hub natural gas futures (NG=F): long when the low-volatility regime is forecast, otherwise cash. The paper finds it is out of the market more than half the time and does not beat Treasury bills.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests this weekly regime-timing rule on Henry Hub natural gas futures, and NG=F with our futures data can reproduce it. It trades a different market from the WTI oil entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.1301, annual return: 0.023192, annual vol: 0.178331
- Where: Table 8, row 'Natural gas-MS-Gaussian' (weekly simulation 1994-2019), using the bracketed yearly values. The Sharpe ratio is over T-bills; its weekly value is 0.0027, and the paper's yearly figure of 0.1301 does not match the usual square-root-of-52 scaling. The return is the annualised mean weekly return.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Input Data Processing and Simulation Dates); our own choice: The 195-return minimum is inferred from the paper's 1521 observations and 1326 simulated weeks. The last settlement of each week is used as the weekly close.
- Rule 2: found in the paper (Section 3.2, Pseudocode and Assumptions)
- Rule 3: found in the paper (Section 3.1, list of six scenarios); our own choice: EM starting values and stopping rule.
- Rule 4: found in the paper (Section 2.2, after Equation (6)); our own choice: The transition matrix is applied in the standard transposed form.
- Rule 5: found in the paper (Section 4, Concluding Remarks, investment strategy); our own choice: Cash replaces Treasury bills. The 0.5 threshold is the paper's, from its Equation (14).

## Notes from extraction to coding
Weekly closes: group the daily NG=F series by calendar week (W-FRI) and take the last available close up to the decision date. Drop missing values. The 195 minimum counts returns, not prices.

EM (deterministic, restarted from the same values at every decision date):
- Start with transition probabilities p11 = p22 = 0.95.
- Start with variances of 0.5x and 2x the sample variance of the residuals.
- Start with an initial state distribution of (0.5, 0.5), and update it from the smoothed probabilities of the first observation.
- Use scaled forward-backward recursions.
- Keep the regime means fixed at zero.
- Stop when the log-likelihood improves by less than 1e-7, or after 500 iterations.
- Floor each variance at a tiny positive number, such as 1e-8.

After fitting, order the regimes by variance and swap the probabilities and transition matrix to match. At the last observation the filtered and smoothed probabilities are identical, so use the last forward (filtered) vector. The one-step forecast is xi_T' P, with P[i,j] = P(next = j | now = i).

The decision is distress only if the forecast is strictly above 0.5. Return weight 1.0 or 0.0 on every weekly date once the minimum history is met, and 0 before it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review natgas-regime-timing-delatorretorres-2019 --match yes` (or `--match no --note "..."`)
