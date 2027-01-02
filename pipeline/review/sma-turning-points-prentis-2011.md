# S&P 500 Turning-Point Rule with 9- and 2-Month Moving Averages (`sma-turning-points-prentis-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Evidence on a New Stock Trading Rule that Produces Higher Returns with Lower Risk (Eric Latimer Prentis, 2011). https://doi.org/10.5539/ijef.v3n1p92
- Found by: openalex (`doi:10.5539/ijef.v3n1p92`); text used: full text (https://ccsenet.org/journal/index.php/ijef/article/download/7033/6863), read in memory, references and proofs removed (4,325 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a complete monthly timing rule that switches between the S&P 500 and 3-month T-bills and reports what it earned. The signal needs only S&P 500 monthly open and close prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Relative Maxima: Sell Stock)
- Rule 2: found in the paper (Section 4.1, S&P Index Services Data)
- Rule 3: found in the paper (Section 3.1, Relative Maxima: Sell Stock); our own choice: Measuring the slope as the one-month change in the moving average in index points.
- Rule 4: found in the paper (Section 3.1, equations (2) to (5))
- Rule 5: found in the paper (Section 3.2, equation (9))
- Rule 6: found in the paper (Section 3.3, flowchart description)
- Rule 7: found in the paper (Section 3.3, Flowchart); our own choice: Starting in BIL if the 9-month average is not rising at the first evaluable month.

## Notes from extraction to coding
Build the monthly series from daily ^GSPC data up to the decision date: close = last close in the calendar month, open = open on the first session of that month. If the open is missing, test only the close. Data start in January 2015, so SMA9 first exists in September 2015 and the first slope m9 in October 2015; initialise the state there. Replay the state machine from that month on every call (stateless and deterministic) and remember the month index of the last declared sell for the two-month block. A sell is declared only when the state is in SPY. Thresholds: math.tan(math.radians(5)), math.tan(math.radians(353)), math.tan(math.radians(355)). Use ^GSPC price levels, not SPY, for all signal calculations, because the thresholds are in index points. Return SPY 1.0 or BIL 1.0, with ^GSPC always 0. The decision date is the last session of the month, so month t is complete.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sma-turning-points-prentis-2011 --match yes` (or `--match no --note "..."`)
