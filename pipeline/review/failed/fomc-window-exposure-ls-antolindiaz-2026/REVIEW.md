# FOMC-Window Currency Exposure Long-Short (FOMC days only) (`fomc-window-exposure-ls-antolindiaz-2026`)

- Outcome: **failed** on 2026-12-14 (AI-generated, unverified)
- Paper: U.S. Interest Rate Surprises and Currency Returns (Juan Antolín-Díaz, Gino Cenedese, Shangqi Han, Lucio Sarno, 2026). https://doi.org/10.1093/rfs/hhag109
- Found by: openalex (`doi:10.1093/rfs/hhag109#fomc-day-only-exposure-long-short`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/advance-article-pdf/doi/10.1093/rfs/hhag109/74821258/hhag109.pdf)
- One of several strategies in this paper: FOMC-day-only exposure long-short: Same G10 currency exposure sort (long top-3, short bottom-3 FOMC-window betas), but held only from the close of each FOMC announcement day to the next weekday's close, with no positions otherwise; uses daily rebalancing on the forex calendar.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The FOMC-day exposure long-short can be approximated with G10 currency pairs by proxying each currency's sensitivity to U.S. policy news with its past FOMC-window co-movement with the dollar, and by holding only across FOMC announcements. The abstract gives no details, so the signal is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hardcode scheduled FOMC statement dates for 2015-2026, since the history needs prior windows for the warm-up. The ~700-session window covers about 2.7 years, so at most about 21 windows are available; use all that are available and require at least 12. Compute window returns from the pair price on F to the price on the next weekday. On a decision date d, treat the window as completed only if its end date is <= d. Output all zeros when the next session is not an FOMC date. Check the sign conversion for USD_xxx pairs carefully.

## Validation
- Code attempts: 4 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 3 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 4 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fomc-window-exposure-ls-antolindiaz-2026 --match yes` (or `--match no --note "..."`)
