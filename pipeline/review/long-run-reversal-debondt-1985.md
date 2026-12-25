# Long-Run Reversal: Buy Past Losers, Short Past Winners (`long-run-reversal-debondt-1985`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Does the Stock Market Overreact? (Werner F. M. De Bondt, Richard H. Thaler, 1985). https://doi.org/10.1111/j.1540-6261.1985.tb05004.x
- Found by: openalex (`doi:10.2307/2327804`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal (past multi-year relative stock returns) needs only daily prices, so a long-losers, short-winners portfolio can be tested on point-in-time S&P 500 members. The formation window has to be shortened to fit the available history.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily frame by taking the last row of each calendar month; the decision date is the month 0 row. Require all 24 month-end values to be non-missing, without forward-filling across months. The price history begins in early 2016, so the first decisions around the end of 2017 should have just enough month-ends (January 2016 to December 2017). Only today's members (the columns supplied as members on the decision date) may be ranked. Make sure floating-point rounding does not push gross exposure above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review long-run-reversal-debondt-1985 --match yes` (or `--match no --note "..."`)
