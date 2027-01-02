# Markov-Switching Volatility Regime Timing of WTI Crude Oil (`ms-regime-oil-delatorre-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Test of Using Markov-Switching GARCH Models in Oil and Natural Gas Trading (Oscar Valdemar De la Torre-Torres, Evaristo Galeana Figueroa, José Álvarez‐García, 2019). https://doi.org/10.3390/en13010129
- Found by: openalex (`doi:10.3390/en13010129`); text used: full text (https://www.mdpi.com/1996-1073/13/1/129/pdf?version=1577343848), read in memory, references and proofs removed (12,757 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test a weekly rule that holds WTI oil futures unless a two-regime Markov-switching model forecasts the high-volatility regime. It needs only past futures returns, and CL=F is the same market. Their best version (Gaussian, constant variance in each regime) is the one described.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.362, annual return: 0.097448, annual vol: 0.269162
- Where: Table 5, row Oil-MS-Gaussian, yearly values in brackets (Sharpe 0.3620, mean return 9.7448%, standard deviation 26.9162%), weekly simulation from 1994 to May 2019, no trading costs. The weekly Sharpe shown is 0.0252, which times the square root of 52 is about 0.18, so the paper's yearly Sharpe looks inconsistently annualised.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Input Data Processing); our own choice: Use of the CL=F front contract with back-adjusted returns, and the last session of the week as the weekly close.
- Rule 2: found in the paper (Section 3.1, after Equation (9)); our own choice: The 195-return minimum is taken from the length of the paper's pre-simulation sample. The window starts with our data, not in 1990.
- Rule 3: found in the paper (Section 3, Methodology, around Equation (15))
- Rule 4: found in the paper (Section 3.1, list of six scenarios, item 1); our own choice: Our own EM estimation settings. Zero regime means follow from fitting on residuals.
- Rule 5: found in the paper (Section 2.2, before Equation (6))
- Rule 6: found in the paper (Section 4, Concluding Remarks, strategy item 1)

## Notes from extraction to coding
Weekly series: take the last available daily price in each calendar week up to the decision date. Compute returns as ln of the ratio of consecutive weekly back-adjusted prices and drop NaNs.

Model: e_t | s_t=k ~ N(0, var_k), with k = 1, 2. Fit by Baum-Welch EM using a scaled forward-backward recursion (Hamilton filter and Kim smoother).

Deterministic starting values (our choice): var1 = 0.5*var(e), var2 = 2.5*var(e), transition matrix [[0.95, 0.05], [0.05, 0.95]], initial state probabilities [0.5, 0.5], updated from the smoothed probabilities at t = 1.

Stop when the log-likelihood gain is below 1e-8 or after 500 iterations. Floor each variance at 1e-8 and clip transition probabilities to [1e-6, 1 - 1e-6].

After fitting, swap the labels if var1 > var2, including the transition matrix and probabilities. At the last observation T, the smoothed probability equals the filtered one.

The paper writes the forecast as Pi times the probability vector. With Pi defined as row = from and column = to, the correct operation is the transpose, as in rule 5.

If the fit gives non-finite values, keep the previous position. Before 195 weekly returns exist, the weight is 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ms-regime-oil-delatorre-2019 --match yes` (or `--match no --note "..."`)
