# Iterated Combination Timing of Corporate Bond Portfolios (`iterated-combination-bond-lin-2017`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Forecasting Corporate Bond Returns with a Large Set of Predictors: An Iterated Combination Approach (Hai Lin, Chunchi Wu, Guofu Zhou, 2018). https://doi.org/10.1287/mnsc.2017.2734
- Found by: openalex (`doi:10.1287/mnsc.2017.2734`); text used: full text (https://figshare.com/articles/journal_contribution/Forecasting_Corporate_Bond_Returns_with_a_Large_Set_of_Predictors_An_Iterated_Combination_Approach/19750996/1/files/35094769.pdf), read in memory, references and proofs removed (7,071 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper times corporate bond portfolios with a monthly iterated weighted combination of one-variable forecasts, and the method and several of its predictors can be built from bond ETF, index and yield prices. Most of the 27 predictors and the long estimation history are unavailable, so this is a low-confidence test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, The Data); our own choice: The choice of five ETFs as the portfolios and month-end decision timing.
- Rule 2: found in the paper (Section 1.1, Eq. (1)); our own choice: ^IRX as the riskless rate.
- Rule 3: found in the paper (Section 2, The Data); our own choice: The subset of seven predictors and the market proxies used to compute them.
- Rule 4: found in the paper (Introduction and Section 1.1, Eqs. (2)-(3)); our own choice: Minimum of 24 month pairs; rolling window limited by the engine.
- Rule 5: found in the paper (Section 1.1, Eq. (5))
- Rule 6: found in the paper (Section 1.2, Eqs. (9)-(11)); our own choice: Using in-sample fitted values within the window to estimate delta.
- Rule 7: found in the paper (Section 1.4)
- Rule 8: found in the paper (Section 3.3, Economic Significance); our own choice: Using all available months for the variance when fewer than 60.
- Rule 9: found in the paper (Section 3.6); our own choice: Equal capital shares across the five portfolios and proportional scaling to a gross exposure of 2.

## Notes from extraction to coding
Month-ends are the last session of each calendar month in the history; the decision date is the latest one. Drop the first month in the window if it has no previous month-end, and also its partial sum of squared returns. A pair (s, s+1) needs all predictors at s and the ETF return in s+1; use the same pairs for all seven regressions and for m. The residual variance is SSR/(n−2). If a predictor has zero variance, leave it out of the combination. If the sum of squared (WC − m) is near zero, set delta = 0. The variance for the raw weight is the sample variance (ddof=1) of the monthly excess returns up to the decision date. ^IRX and ^TYX are quoted in percent; ^IRX can be near zero or slightly negative, which is fine. Forward-fill index closes missing on an NYSE session. A portfolio with insufficient data gets weight 0, and the other sleeves still use a divisor of 5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review iterated-combination-bond-lin-2017 --match yes` (or `--match no --note "..."`)
