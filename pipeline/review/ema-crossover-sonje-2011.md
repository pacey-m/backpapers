# S&P 500 50/200-Day Exponential Moving Average Crossover (`ema-crossover-sonje-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Efficient market hypothesis: is the Croatian stock market as (in)efficient as the U.S. market (Velimir Šonje, Denis Alajbeg, Zoran Bubaš, 2011). https://doi.org/10.3326/fintp.35.3.3
- Found by: openalex (`doi:10.3326/fintp.35.3.3`); text used: full text (https://hrcak.srce.hr/file/106565), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define a 50/200-day exponential moving average crossover with entries, exits and a cash position, and report its results on the S&P 500, which SPY and the index's daily closes can copy. The same rule on Croatia's CROBEX cannot be built because that index is not in our data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0439, annual vol: None
- Where: Table 3, p. 318: 50/200 EMA on the S&P 500, 2 September 1997 to 2 September 2010, average annual return 4.39% (index 1.41%), with 1% transaction costs and 3% a year on cash. Table 4 gives 6.74% for 1950-2010. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, p. 310); our own choice: Trading SPY as the stand-in for the index.
- Rule 2: found in the paper (Section 3.2, equations (2)-(3), p. 309); our own choice: Starting each average at the first available close.
- Rule 3: found in the paper (Section 3.2, p. 310); our own choice: Execution at the next close instead of the next open.
- Rule 4: found in the paper (Section 3.2, p. 310); our own choice: Execution at the next close instead of the next open.
- Rule 5: found in the paper (Section 3.2, p. 310); our own choice: Taking the position from the current order of the averages at the first decision date.

## Notes from extraction to coding
Use pandas ewm(span=N, adjust=False).mean() on the ^GSPC close series with missing values dropped, over all history available up to the decision date (expanding window, not a truncated one). Keep the function stateless: the position is long if the last non-zero sign of (EMA50 - EMA200) is positive, which reproduces 'hold until the opposite crossover' and also covers exact ties. Hold cash if fewer than 200 closes are available. ^GSPC must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ema-crossover-sonje-2011 --match yes` (or `--match no --note "..."`)
