# 10-Day Moving-Average Timing of Volatility Deciles (High minus Low) (`ma-timing-highvol-decile-lutey-2022`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Robust Testing for Bollinger Band, Moving Average and Relative Strength Index (Matt Lutey, 2022). https://doi.org/10.58886/jfi.v20i1.3218
- Found by: openalex (`doi:10.58886/jfi.v20i1.3218`); text used: full text (https://jfi-aof.org/index.php/jfi/article/download/3218/3088), read in memory, references and proofs removed (1,959 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's strongest result, a 10-day moving-average timing rule on volatility-sorted portfolios, needs only daily stock prices, so it can be tested on point-in-time S&P 500 members. The paper also reports the high-minus-low volatility version, which is the one described here.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.1778, annual return: 0.3282, annual vol: 0.1289
- Where: Table 1 (c), Panel B, High-Low row, p. 37: MA(10) timing portfolios, 1963-2019. The Sharpe ratio is printed as 217.78, which is on a scale of 100. NYSE/AMEX volatility deciles, before trading costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section II, Data and Methodology, p. 30); our own choice: The minimum of 200 daily returns for a stock to be ranked; use of S&P 500 members.
- Rule 2: found in the paper (Section II, p. 30); our own choice: Re-ranking current members when index membership changes during the year.
- Rule 3: found in the paper (Section II, p. 30); our own choice: Compounding average daily returns and using current constituents for the 10-day window.
- Rule 4: found in the paper (Section III, Results, p. 31)
- Rule 5: found in the paper (Table 1 (c) caption, p. 37)
- Rule 6: found in the paper (Section III, discussion of Table 1, p. 32); our own choice: Taking the long-short column as the traded version and its 100%/100% sizing.
- Rule 7: found in the paper (Section III, p. 32); our own choice: Cash earns nothing in our engine.
- Rule 8: found in the paper (Table 1 (c) caption, p. 37); our own choice: Fill at the next session's close and daily reset of equal weights.

## Notes from extraction to coding
Compute daily returns from adjusted closes without forward-filling across gaps. The previous-year standard deviation uses returns dated within calendar year Y-1, where Y is the year of the decision date; the first return of Y-1 may use the last close of Y-2. Rank ascending with ties broken by ticker, then use np.array_split into 10 groups (first = decile 1, last = decile 10). Only stocks with a valid close on the decision date are eligible and weighted. For each decile, take the last 9 daily returns (cross-sectional mean, ignoring NaN), build 10 index values starting at 1.0, and compare the last value with the mean of all 10. If the previous calendar year is not in the history window or fewer than 100 stocks are eligible, return all zeros. Return a full weight set every day, with zeros for any stock no longer held.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-timing-highvol-decile-lutey-2022 --match yes` (or `--match no --note "..."`)
