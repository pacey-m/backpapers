# Fibonacci Retracement Trading in US Energy Stocks (`fibonacci-energy-gurrib-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical Analysis, Energy Cryptos and Energy Equity Markets (Ikhlaas Gurrib, 2022). https://doi.org/10.32479/ijeep.11015
- Found by: openalex (`doi:10.32479/ijeep.11015`); text used: full text (https://econjournals.com/index.php/ijeep/article/download/11015/6680), read in memory, references and proofs removed (9,618 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a daily Fibonacci-retracement rule on the ten largest US energy stocks and reports what it earned, and the signal needs only daily closes. Position sizing and some trend and swing details are left open, so the copy is graded low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data); our own choice: SIC-code definition of energy, S&P 500 members instead of S&P 1500, monthly re-selection by market value
- Rule 2: found in the paper (Section 5.2 (also Section 4.3)); our own choice: window rolled every session; zero slope counts as downtrend; no minimum segment length
- Rule 3: found in the paper (Section 5.3); our own choice: highest and lowest closing prices; previous segment defined by the daily slope sign
- Rule 4: found in the paper (Section 4.1); our own choice: support levels assigned to uptrends and resistance levels to downtrends, as implied by the discussion of violations
- Rule 5: found in the paper (Section 5.3, trading rule table); our own choice: both closes compared with the level in force on day t
- Rule 6: found in the paper (Section 5.3); our own choice: no reset of accumulated units after the paper's sample window
- Rule 7: our own choice: portfolio weights of 2% per unit, 100% gross cap and trading only on signals or selection changes

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules flip the trend whenever a daily rolling 50-session slope changes sign, allowing one-day segments whose high-low range is zero or tiny. Section 4.3 sets a 50-day minimum to avoid unreliable trends. Each up or down segment, which supplies the swing points, should last at least 50 sessions (e.g. slopes on consecutive 50-session blocks). (the paper: "We chose a minimum of 50 days to allow the regression to capture")

## Notes from extraction to coding
Compute signals per ticker from its own non-missing adjusted closes over the full history available, so trend segments and swing points are already defined before 2017-11-21. Count units only from that date. Because n is recomputed from history, the function can be stateless: a stock entering the selection gets the n it would have accumulated since 2017-11-21. The first segment in the data only supplies H and L for the second one. Do not add a minimum segment length. If D = 0 (a one-session previous segment), the levels collapse to one price; apply the strict inequalities as written, and the uptrend and downtrend formulas need no special case. 'Last session of the previous month' means the last session of the calendar month before the decision date. If fewer than 10 eligible stocks have a market value and a month-end close, use all that do. Return 'no change' when no selected stock has a signal today and the set of held tickers matches the selected tickers with n != 0. Otherwise return the full target weights, with names no longer selected set to zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fibonacci-energy-gurrib-2022 --match yes` (or `--match no --note "..."`)
