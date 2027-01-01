# Low-Beta Minus High-Beta Stock Spread (Low Risk Anomaly) (`low-beta-spread-baker-2015`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: Do Strict Capital Requirements Raise the Cost of Capital? Bank Regulation, Capital Structure, and the Low-Risk Anomaly (Malcolm P. Baker, Jeffrey A. Wurgler, 2015). https://doi.org/10.1257/aer.p20151092
- Found by: openalex (`doi:10.1257/aer.p20151092`); text used: full text (https://www.aeaweb.org/aer/app/10505/P2015_1092_app.pdf), read in memory, references and proofs removed (7,712 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper sorts stocks by trailing beta every month and reports the high-minus-low spread, both within banks (its focus) and on all CRSP stocks (Table 8). Banks cannot be identified from our data, but the all-stock version can be run on S&P 500 members, with equal instead of value weights.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 8 caption (robustness)); our own choice: S&P 500 members as the stock universe, VTI as the market and ^IRX as the riskless rate.
- Rule 2: found in the paper (Section III.A); our own choice: ^IRX as the riskless rate series; the window is limited to about 32 months by the engine.
- Rule 3: found in the paper (Table 6 caption)
- Rule 4: found in the paper (Table 6 caption); our own choice: Equal weighting for the all-stock sample, forced by the lack of market capitalisations.

## Notes from extraction to coding
Month-end closes are the last available session of each calendar month; on a rebalance date, that date is the latest month-end. Compute monthly returns only where both month-end closes exist (no forward filling across missing months), and require at least 24 paired stock and market observations. S&P 500 prices start in 2016, so the first date with 24 returns is around January 2018; return all-zero weights before that. Use all month-ends in the supplied window, capped at the last 60 returns. A partial first month in the window is harmless if its last session is used as a month-end close. The number of names per side is round(0.3 * N), taken from each end of the sorted betas, with ties broken by ticker name. VTI, ^IRX and any non-member columns are excluded from the ranking and get weight 0. If ^IRX is missing at a month-end, use its last earlier value.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 700 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review low-beta-spread-baker-2015 --match yes` (or `--match no --note "..."`)
