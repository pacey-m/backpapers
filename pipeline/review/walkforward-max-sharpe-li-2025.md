# Walk-Forward Maximum-Sharpe Portfolio of SPY, QQQ and Gold (`walkforward-max-sharpe-li-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Application of Bitcoin in Investment Strategy (H. C. Li, 2025). https://doi.org/10.4236/me.2025.162014
- Found by: openalex (`doi:10.4236/me.2025.162014`); text used: full text (https://www.scirp.org/pdf/me2025162_47203903.pdf), read in memory, references and proofs removed (3,840 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies maximum-Sharpe weights estimated on past data to the following period, with and without bitcoin. The SPY, GLD and QQQ version can be copied on the authors' own instruments, while the bitcoin version needs a loose proxy and is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.84, annual return: None, annual vol: None
- Where: Table 9, p. 315: optimal Sharpe ratio portfolio of SPY + GLD + QQQ (GLD 0.59, QQQ 0.41). This is an in-sample optimisation, not the walk-forward rule; Table 10 gives 0.87 for the same combination.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.8, p. 319)
- Rule 2: found in the paper (Section 4.7, p. 317); our own choice: The period is taken to be a calendar year, with weights set at the end of December.
- Rule 3: found in the paper (Section 5.1, p. 322); our own choice: Expanding window starting in January 2017, the start of the paper's out-of-sample data.
- Rule 4: found in the paper (Section 3.2, p. 308); our own choice: Use of adjusted closes and the sample covariance estimator.
- Rule 5: found in the paper (Section 4.7, p. 318); our own choice: Long-only, fully invested constraint, inferred from the reported weights.
- Rule 6: found in the paper (Section 4.7, p. 317); our own choice: Monthly reset to the target weights within the year.

## Notes from extraction to coding
Keep the function stateless. On each month-end decision date, set the cutoff year to the decision year if the date is the last session of December, otherwise to the previous year. Estimate on the monthly returns from January 2017 (this needs the December 2016 month-end close) through December of the cutoff year, and return those weights. This also covers a first call at the end of January 2018. Use the sample covariance (ddof=1). Solve the 3-asset long-only maximum-Sharpe problem exactly: for each non-empty subset of assets compute w proportional to inv(cov)*mean, keep only solutions with all weights positive after normalising to sum 1 (the raw solution must have a positive sum), and pick the one with the highest Sharpe ratio; include the single-asset portfolios as candidates. If every mean is non-positive (not expected), the same candidate search picks the highest (least negative) Sharpe ratio. If fewer than 12 monthly returns are available, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review walkforward-max-sharpe-li-2025 --match yes` (or `--match no --note "..."`)
