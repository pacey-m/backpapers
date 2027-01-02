# Signed Path Dependence on Currencies (Monthly Dynamic Moving Average) (`signed-path-fx-dias-2020`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: A Non-parametric Test and Predictive Model for Signed Path Dependence (Fabio Silva Dias, Gareth William Peters, 2020). https://doi.org/10.1007/s10614-019-09934-7
- Found by: openalex (`doi:10.1007/s10614-019-09934-7`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10614-019-09934-7.pdf), read in memory, references and proofs removed (4,830 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's monthly sign-prediction strategy on currencies can be built with the authors' own estimation window and a full backtest, as a loose copy on 9 of their 16 currencies. The monthly equity-index version is not used because its window of about 110 months leaves under three years of backtest on ETF prices from 2015, and the window is not to be shortened.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No annualised figure for this specification. Table 8 (monthly currencies, DMA, gross of costs, April 2008 to May 2017, 16 currencies) gives only a monthly, not annualised, Sharpe ratio of -0.0065.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, first paragraph); our own choice: Restricting to the nine G10 currencies is forced by the data.
- Rule 2: found in the paper (Section 5, second paragraph)
- Rule 3: found in the paper (Section 5, paragraph before Table 3); our own choice: The number 110 is inferred from half of the 221 monthly observations.
- Rule 4: found in the paper (Appendix B, last paragraph); our own choice: Anchoring tuning to March and September.
- Rule 5: found in the paper (Section 3, hypothesis H0 and Theorem 4); our own choice: Horizon of 5 taken from the correlation tables; demeaning follows Assumption 1.
- Rule 6: found in the paper (Appendix B, description of method Update, Tune stage); our own choice: The 5% significance level.
- Rule 7: found in the paper (Appendix B, description of method Update, Train stage); our own choice: Candidate lookbacks 1 to 12 and the tie-break.
- Rule 8: found in the paper (Appendix B, description of method Predict)
- Rule 9: found in the paper (Section 5, performance metrics); our own choice: Slices of 1/9 because only nine currencies are available.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade currencies, which the paper finds not economically significant. Its main result is daily DMA on 21 MSCI country equity indices (USD total returns), computable with US-listed country ETFs. Use those ETFs, equally weighted, with adjusted-close returns and the same procedure, shortening the window only as far as ETF history requires. (the paper: "The strategies proposed obtained their best performance when trading equities")

## Notes from extraction to coding
Request all available history (at least about 2600 sessions): 110 monthly returns plus up to 5 months back to the tuning date. Build month-end closes from each pair's own non-missing daily prices, using the last session of each month; the decision date is itself a month-end. The tuning date is the latest March or September month-end at or before the decision date, so in March and September the tuning uses data through the decision date. Recompute parameters from the calendar and data on each call rather than relying on a call counter. Training is skipped if the currency is not traded. In the training validation, the lookback sum for the first returns of the second half reaches back into the first half. sign(0) = 0. Return a full weight vector every month.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: AUD_USD is priced only from 2015-01-01: with lookback 2600 the backtest could start only 2024-12-20, leaving 2.0 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review signed-path-fx-dias-2020 --match yes` (or `--match no --note "..."`)
