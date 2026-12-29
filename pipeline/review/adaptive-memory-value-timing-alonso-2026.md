# Changepoint-Filter Timing of the Value Factor (`adaptive-memory-value-timing-alonso-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: When Does a Changepoint Filter Improve Factor Forecasts? (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.24958420
- Found by: openalex (`doi:10.5281/zenodo.24958420`); text used: full text (https://zenodo.org/records/24958421/files/Changepoint_Filters_24958421_Rev.pdf), read in memory, references and proofs removed (932 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's only traded strategy is a changepoint-weighted forecast that sets a monthly long or short position in the U.S. value factor (HML). It needs only monthly returns, which value and growth ETFs can proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.378, annual return: 0.0334, annual vol: None
- Where: Table 1, row BOCPD 24: monthly U.S. HML exposure decisions, 1990-2025, net of a 10 bp one-way cost on the overlay (excluding the cost of maintaining the underlying HML portfolios).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4); our own choice: ETF proxies for HML and the length of the history window
- Rule 2: found in the paper (Section 1)
- Rule 3: found in the paper (Section 4)
- Rule 4: found in the paper (Section 2)
- Rule 5: found in the paper (Section 2)
- Rule 6: found in the paper (Section 2)
- Rule 7: found in the paper (Section 4); our own choice: rebuilding the path from a zero position inside the window
- Rule 8: found in the paper (Section 4); our own choice: mapping the HML exposure to four ETF weights

## Notes from extraction to coding
The decision date is a month-end, so the last row is the current month's close. Take the last row of each calendar month in the window, then compute returns; do not use a partial first return.

Work with log densities (math.lgamma) and normalise with a max subtraction. Student-t log density with nu = 2a and s2 = b*(1+1/K)/a: lgamma((nu+1)/2) - lgamma(nu/2) - 0.5*log(nu*pi*s2) - (nu+1)/2 * log(1 + (y-m)^2/(nu*s2)).

For the j-th return (j = 0, 1, ...), ages run from 0 to j. Age r uses exactly the r returns immediately before the one being predicted. For j = 0, q = [1] on age 0. After the update, p is indexed by ages 1..j+1.

After each update, form the next-month q and update f. The first pre-data forecast has mbar = 0, so f stays at 0. If fewer than 12 monthly returns are available, return zero weights (our choice).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adaptive-memory-value-timing-alonso-2026 --match yes` (or `--match no --note "..."`)
