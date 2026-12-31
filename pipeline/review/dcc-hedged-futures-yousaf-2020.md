# DCC-GARCH Hedged Pairs on Equity, Treasury and Gold Futures (`dcc-hedged-futures-yousaf-2020`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The COVID-19 outbreak and high frequency information transmission between major cryptocurrencies: Evidence from the VAR-DCC-GARCH approach (Imran Yousaf, Shoaib Ali, 2020). https://doi.org/10.1016/j.bir.2020.10.003
- Found by: openalex (`doi:10.1016/j.bir.2020.10.003#dcc-garch-hedged-pairs-across-futures`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC7550079/), read in memory, references and proofs removed (6,750 characters)
- One of several strategies in this paper: DCC-GARCH hedged pairs across futures: Apply the same conditional hedge-ratio pairs to ES=F, ZN=F and GC=F futures (ES against ZN, ES against GC, ZN against GC): long the first market and short its DCC-GARCH hedge ratio of the second, re-estimated on a rolling window and rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a time-varying hedged pair: long one asset and short h_xy/h_y of the other, with the moments from a VAR(1)-DCC-GARCH model. Applied unchanged to equity, Treasury and gold futures, it needs only daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1); our own choice: Futures markets instead of cryptocurrencies, and daily instead of hourly returns.
- Rule 2: found in the paper (Section 2.1); our own choice: Fitting the VAR by least squares as a separate first step.
- Rule 3: found in the paper (Table 4, notes); our own choice: The exact functional form with cross terms is inferred from the coefficients reported in Table 4, Panel B.
- Rule 4: found in the paper (Section 2.1); our own choice: The standard Engle recursion, since the printed equations are not readable in the text.
- Rule 5: found in the paper (Section 2.1); our own choice: 500-day rolling window, monthly re-estimation and daily filtering.
- Rule 6: found in the paper (Section 2.2); our own choice: Using the one-step-ahead covariance forecast.
- Rule 7: found in the paper (Section 4.3); our own choice: Mapping the three pairs to ES, ZN and GC, and weighting each pair one third.
- Rule 8: our own choice: The gross exposure cap of 2 and daily rebalancing to target.

## Notes from extraction to coding
Scale returns by 100 for numerical stability. The estimation cut-off is the last session of the month before the decision date's month, derived from the history passed in. Parameters may be cached by that cut-off date, and results must not depend on call order. Take 500 VAR residuals (501 returns) ending at the cut-off. Then filter the VAR residuals, h, Q from the start of that window through day t with the fixed parameters.

Initialise h at the sample residual variances and Q at Qbar. Compute Qbar from the estimation window only.

Variance optimiser (21 parameters): start at a_ii = 0.05, b_ii = 0.90, cross terms 0, c_i = 0.05 * sample variance. Use BFGS with numerical gradients and backtracking, or a similar deterministic routine. Vectorise the recursion over parameter perturbations to keep it fast. Constraints: c_i > 0, a_ii >= 0, b_ii >= 0, cross terms may be negative, spectral radius of A+B < 0.999. Reject (penalise) any parameter set giving h <= 1e-6 * sample variance. Do not warm-start from earlier months, so results stay independent of call order. Cap iterations at about 200.

The likelihood in step 1 is the sum over i of log h_i,t + e_i,t^2 / h_i,t.

Step 2 (th1, th2): use a coarse grid followed by local refinement. The likelihood is log det R_t + z' R_t^-1 z.

In filtering after the cut-off, floor h at 1e-6 * sample variance. If fewer than 501 joint returns are available, return zero weights. If estimation fails numerically, fall back to the starting parameters.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dcc-hedged-futures-yousaf-2020 --match yes` (or `--match no --note "..."`)
