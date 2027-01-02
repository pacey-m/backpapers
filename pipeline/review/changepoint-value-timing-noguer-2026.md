# Changepoint-Filter Timing of the Value Spread (`changepoint-value-timing-noguer-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: When Does a Changepoint Filter Improve Factor Forecasts? (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.24958420
- Found by: openalex (`doi:10.5281/zenodo.24958420`); text used: full text (https://zenodo.org/records/24958421/files/Changepoint_Filters_24958421_Rev.pdf), read in memory, references and proofs removed (932 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's only trading rule times the U.S. value factor (HML), not the size spread, and it can be rebuilt from S&P 500 prices and accounts with a shorter filter history. The paper tests no trade on regional factors or futures, so the existing 'Cross-Asset Futures' entry from this paper looks unsupported and should be checked.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.378, annual return: 0.0334, annual vol: None
- Where: Table 1, row BOCPD 24: monthly U.S. HML overlay, 1990-2025, net of a 10 bp cost on changes in the overlay only (not the underlying stock trading).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4); our own choice: S&P 500 members as the stock universe
- Rule 2: found in the paper (Section 4); our own choice: Construction details (formation date, book equity, breakpoints, weighting) follow the French library, not stated in the paper
- Rule 3: found in the paper (Section 4); our own choice: History length limited by data; minimum of 12 months
- Rule 4: found in the paper (Section 4)
- Rule 5: found in the paper (Section 1)
- Rule 6: found in the paper (Section 2)
- Rule 7: found in the paper (Section 4)
- Rule 8: found in the paper (Section 2); our own choice: Starting the position path at zero at the first available month
- Rule 9: found in the paper (Section 4); our own choice: Leg scaling of 100% long and 100% short per unit of position

## Notes from extraction to coding
Decide at month-end. Monthly closes are the last session of each month in the window; skip the partial first month.

June formation for year y: use the last session of June y. Use the latest fiscal year ending in calendar year y-1 that was filed before that June date.

Market value at an earlier date d = current market value * close(d) / close(today). If the December close of y-1 is before the window, use the stock's earliest close in the window. For months whose June formation date is before the window, apply the same earliest-close fallback to the June size.

Value weights within a corner portfolio for a month use market value at the previous month-end. Drop stocks with no price at either end of that month.

The traded weights on the decision date use the latest June formation at or before that date (at a June month-end, the new formation), with current market values as weights. Each corner portfolio's weights sum to 1, then multiply by 0.5*f (positive for value, negative for growth). Gross exposure is at most 2; guard against rounding above 2.

Compute the filter in log space (use math.lgamma for the Student t density). The density of a scaled t uses scale = sqrt(b*(1+1/K)/a) and df = 2a.

Position recursion: for each history month t from the first, forecast from the returns before t, clip the previous f (start 0) into the band, then into [-1, 1]. The final step forecasts the coming month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review changepoint-value-timing-noguer-2026 --match yes` (or `--match no --note "..."`)
