# Market Timing with the Dividend-Price Ratio (`dividend-yield-timing-campbell-1988`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Dividend-Price Ratio and Expectations of Future Dividends and Discount Factors (John Campbell, Robert J. Shiller, 1988). https://doi.org/10.3386/w2100
- Found by: openalex (`doi:10.3386/w2100`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w2100)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The dividend-price ratio is the classic market-timing signal from this paper, and a trailing S&P 500 dividend yield can be recovered from free prices by comparing SPY's dividend-adjusted return with the S&P 500 price index return. The trading rule itself is our assumption, since the paper is a present-value and VAR study.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end series by taking the last available session of each calendar month in the history passed in (the decision date is the last one). Align SPY and ^GSPC on the same dates and drop months where either is missing. The history is at most about 700 sessions (about 33 month-ends), which gives about 21 DY values; use the last 20. Use month-end to month-end ratios rather than a 252-session window, so that each 12-month span contains exactly four quarterly SPY ex-dividend dates. The first month-end in a truncated window is still that month's last session, so it is usable. Return weight 0 for ^GSPC.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dividend-yield-timing-campbell-1988 --match yes` (or `--match no --note "..."`)
