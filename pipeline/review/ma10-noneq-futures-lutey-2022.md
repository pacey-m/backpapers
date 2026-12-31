# 10-Day Moving-Average Timing of Bond, Commodity and Currency Futures (`ma10-noneq-futures-lutey-2022`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Robust Testing for Bollinger Band, Moving Average and Relative Strength Index (Matt Lutey, 2022). https://doi.org/10.58886/jfi.v20i1.3218
- Found by: openalex (`doi:10.58886/jfi.v20i1.3218#10-day-moving-average-trend-on-non-equity-futures`); text used: full text (https://jfi-aof.org/index.php/jfi/article/download/3218/3088), read in memory, references and proofs removed (1,959 characters)
- One of several strategies in this paper: 10-Day Moving Average Trend on Non-Equity Futures: Each day, hold each of a set of Treasury, energy, metal, grain, livestock and currency futures (ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F) long with an equal share only while its price index is above its 10-day simple moving average, otherwise stay flat in that market.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right that the paper tests MA(10) only on US stock portfolios, but this assignment counts the authors' rule applied unchanged to another market as theirs. The rules are therefore kept, and the transfer is now stated more plainly; a stock-decile version would not be this non-equity entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 1(c), p. 37, gives MA(10) Sharpe ratios only for equity volatility decile portfolios; no figure is comparable to this futures version.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The twelve futures markets and the equal 1/12 slices; the paper trades only US stock portfolios.
- Rule 2: found in the paper (Section III, Results, p. 31); our own choice: Use of back-adjusted futures prices.
- Rule 3: found in the paper (Table 1(c) caption, p. 37); our own choice: Applying it to futures with a weight of 1/12 per market.
- Rule 4: found in the paper (Section II, Data and Methodology, p. 30); our own choice: Idle slices earn nothing and are not reallocated.
- Rule 5: found in the paper (Table 1(c) caption, p. 37); our own choice: Execution at the next session's close.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry times Treasury, commodity and currency futures, but the paper has no such strategy, not even as a side test. It applies MA(10) only to US stock portfolios sorted by volatility (also size). Rule should time volatility-decile portfolios built from available US stocks, sorted annually on prior-year daily volatility and equal-weighted.

## Notes from extraction to coding
Use the last 10 available closes of each future, including the decision date. If a market has fewer than 10 valid closes or no current price, set its weight to 0. Compute each market's average on its own non-missing closes. The position is a pure state rule (close above average means long), so no crossing history or entry tracking is needed, and the first decision follows the same test. Return the full target weight vector on every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma10-noneq-futures-lutey-2022 --match yes` (or `--match no --note "..."`)
