# Stock-Bond Timing by Relative Dividend Yield (`dividend-yield-timing-hens-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Escaping the Backtesting Illusion (Thorsten Hens, Klaus Reiner Schenk–Hoppé, Mathis-Hendrik Woesthoff, 2019). https://doi.org/10.3905/jpm.2019.1.123
- Found by: openalex (`doi:10.3905/jpm.2019.1.123`); text used: full text (https://pure.manchester.ac.uk/ws/files/132181147/Impact_survival_test_JPM_2019_07_10.pdf), read in memory, references and proofs removed (2,867 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and backtests two monthly rules that split capital between the S&P 500 and 10-year US government bonds, and both signals can be computed from Yahoo data. The relative dividend yield rule is described here because the authors conclude it is the sustainable one and define it first.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.351, annual return: 0.0678, annual vol: None
- Where: Exhibit 2, reversal (relative dividend yield), a = 1, with transaction costs, full sample 1871.01-2018.12. The return is the average annual log return.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data section); our own choice: Deciding on the last session of the month.
- Rule 2: found in the paper (Data section); our own choice: Building the monthly price as the average of daily closes, following how Shiller's data are constructed.
- Rule 3: found in the paper (Backtest section, definition of the index return); our own choice: Backing dividends out of the total return and price indices and averaging them over 12 months.
- Rule 4: found in the paper (Data section); our own choice: Averaging daily ^TNX over the month and converting to a monthly rate by compounding.
- Rule 5: found in the paper (Strategies paragraph, signal formulas)
- Rule 6: found in the paper (Strategies paragraph; Survival test section for a = 1); our own choice: Taking a = 1 from the survival tests among the four values the paper reports.
- Rule 7: found in the paper (Strategies paragraph)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade relative strength, whose backtest edge the authors call illusory; their conclusion endorses relative dividend yield. Use s = (d/q(t-1) − i)/(i + d/q(t-1)), with i = i(t-1) and d = monthly S&P dividends (derivable from ^SP500TR versus ^GSPC). Lambda = arctan(a·s)/π + 1/2, with a = 1 as in the survival test. (the paper: "long run only the fundamental strategy is sustainable")

## Notes from extraction to coding
Align ^GSPC and ^SP500TR on dates where both have a value before computing daily returns. Daily dividend points = GSPC[prev] * (TR/TR[prev] - GSPC/GSPC[prev]). Do not clip small negative values from rounding; they net out in the 12-month sum. Require 12 complete calendar months of dividend points (the first month of the data lacks its first day, so start counting from the second month or from 2016). Group monthly values by calendar month using data up to and including the decision date; the current month is complete on its last session. Drop NaNs before averaging (^TNX can have missing days). ^TNX is quoted in percent (4.25 means 4.25%). The yield and price are those of month t-1, while the dividend window ends in month t. If data is missing, return 'no change' (no position before the first valid signal). The three ^ tickers must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dividend-yield-timing-hens-2019 --match yes` (or `--match no --note "..."`)
