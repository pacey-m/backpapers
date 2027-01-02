# Short Carry for Two Months After a Currency Stress Jump (`crisis-carry-unwind-kohler-2010`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Exchange Rates During Financial Crises (Marion Kohler, 2010). https://www.bis.org/publ/qtrpdf/r_qt1003f.htm
- Found by: openalex (`title:exchange rates during financial crises`); text used: full text (https://www.bis.org/publications/exchange-rates-during-financial-crises_1.pdf), read in memory, references and proofs removed (2,368 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms no portfolio, but it reports that in the two months after a crisis date, currencies with higher prior interest rates depreciated more, clearly so in 1998 and 2008. This can be traded on G10 currency pairs, although the crisis trigger has to be defined by us.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Exchange rates and interest rate differentials during the crises, p. 46); our own choice: Restricting the paper's 33 economies to the G10 and expressing rates relative to the dollar.
- Rule 2: found in the paper (Uncertainty, risk aversion and safe haven currencies, p. 42); our own choice: Realised instead of implied volatility, the 21-weekday window and the simple average over nine pairs.
- Rule 3: found in the paper (Graph 4, footnote 1, p. 47); our own choice: The 90th percentile threshold, the 1,300-weekday reference window, the upward-crossing condition and ignoring signals inside an open window.
- Rule 4: found in the paper (Exchange rates and interest rate differentials during the crises, p. 46); our own choice: Six months counted as 130 weekdays.
- Rule 5: found in the paper (Exchange rates and interest rate differentials during the crises, p. 46); our own choice: The long-short portfolio, three currencies per side and equal weights.
- Rule 6: found in the paper (Graph 4, footnote 1, p. 47); our own choice: The exact exit day.
- Rule 7: our own choice: Holding cash outside the crisis windows.

## Notes from extraction to coding
Request the longest history available (forex from 1999), because the crisis windows are path dependent: walk forward from the first date on which 1,300 values of the stress measure exist and rebuild the sequence of crisis dates, so the state does not depend on when the backtest starts. The threshold on day t uses the measure's values on t-1300 to t-1, and the previous day's comparison uses the previous day's own threshold. A window opened on date d is open for weekdays from d up to, but not including, the first weekday on or after d plus two calendar months (pandas DateOffset(months=2)). A new crisis date needs a fresh upward crossing after the window has closed; staying above the threshold does not reopen it. Set the weights on the crisis date, return 'no change' while the window is open, and return zeros on the exit day. If the first decision falls inside an open window, enter the weights fixed at that window's crisis date. Check the sign convention of the rate difference: a currency's rate minus the dollar rate must be positive when that currency yields more than the dollar. Break ties in the ranking by currency code.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crisis-carry-unwind-kohler-2010 --match yes` (or `--match no --note "..."`)
