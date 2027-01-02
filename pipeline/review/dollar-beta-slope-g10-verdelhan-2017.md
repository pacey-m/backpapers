# High Dollar Beta Currencies Timed by the Average Forward Discount (`dollar-beta-slope-g10-verdelhan-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Share of Systematic Variation in Bilateral Exchange Rates (Adrien Verdelhan, 2018). https://doi.org/10.1111/jofi.12587
- Found by: openalex (`doi:10.1111/jofi.12587`); text used: full text (http://www.aeaweb.org/aea/2013conference/program/retrieve.php?pdfid=120), read in memory, references and proofs removed (14,590 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper sorts currencies monthly on rolling dollar betas and trades the high-beta portfolio long or short against the dollar by the sign of the average forward discount, reporting its return and Sharpe ratio. All inputs can be computed from daily currency pairs and their interest rates, here on the G10 part of the authors' currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.67, annual return: 0.0714, annual vol: 0.1064
- Where: Table 4, Panel I, portfolio 6 (highest dollar beta, direction set by the average forward discount), log excess returns before bid-ask spreads, 12/1988-12/2010, developed and emerging currencies. With bid-ask spreads the table gives a mean of 5.84% and no Sharpe ratio; the introduction cites 6.3% and a Sharpe ratio of almost 0.6 after costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data Appendix); our own choice: Restricting the universe to the nine non-dollar G10 currencies
- Rule 2: found in the paper (Section 2.1, Notation and Data)
- Rule 3: found in the paper (Introduction); our own choice: Two currencies on each side of the carry factor
- Rule 4: found in the paper (Section 3.1); our own choice: Reading the regression as the full Section 2.2 specification and ending the window at the last completed month
- Rule 5: found in the paper (Section 3.1); our own choice: Two currencies in the high-beta portfolio
- Rule 6: found in the paper (Section 3.1); our own choice: Averaging over the nine G10 currencies only
- Rule 7: found in the paper (Introduction); our own choice: Gross exposure of 100% and equal weights within the portfolio

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules short the low-beta pair against the high-beta pair, with the forward-discount direction on both. Section 3 and Table 4 have no such timed spread; high-minus-low appears only untimed, as a factor. Trade only the high-beta portfolio against the dollar: long when the average forward discount is positive, short otherwise. (the paper: "After transaction costs, the high dollar-beta portfolio still returns 6.3% on average")

## Notes from extraction to coding
Convert every pair to the 'currency against USD' view first: price in USD per currency = close for XXX_USD and 1/close for USD_XXX, so s_c = -log(that price). Make d_c = rate of c minus USD rate, checking the sign convention of the engine's pair rate difference (flip it for USD_XXX pairs if it is base minus quote). Month-end values are the last available close and rate difference in each calendar month. The regression needs 61 month-ends (60 changes), so request about 1,400 weekday sessions of history; currency data start in 1999, so the backtest can start in 2018. Return all zeros if fewer than 61 month-ends exist. The regressor d_i and its product with carry use the value at the month-end before each change. The scaling of d (annual or monthly, percent or fraction) does not affect the dollar beta. Use np.linalg.lstsq. Break ties in rate or beta rankings by a fixed ticker order so the result is deterministic. Only the two highest-beta currencies are held; map currency exposure to pair weights by flipping the sign for USD_XXX pairs. Gross exposure is exactly 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dollar-beta-slope-g10-verdelhan-2017 --match yes` (or `--match no --note "..."`)
