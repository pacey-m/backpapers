# FOMC Exposure Long-Short in G10 Currencies (`fomc-fx-exposure-ls-antolindiaz-2026`)

- Outcome: **failed** on 2026-12-13 (AI-generated, unverified)
- Paper: U.S. Interest Rate Surprises and Currency Returns (Juan Antolín-Díaz, Gino Cenedese, Shangqi Han, Lucio Sarno, 2026). https://doi.org/10.1093/rfs/hhag109
- Found by: openalex (`doi:10.1093/rfs/hhag109`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/advance-article-pdf/doi/10.1093/rfs/hhag109/74821258/hhag109.pdf)
- Model: claude-opus-5-5
- Decision: replicate. The paper's exposure signal comes from intraday interest-rate shocks around FOMC announcements, which free data cannot supply. A testable proxy can be built from daily G10 currency prices: each currency's sensitivity to the dollar's move over FOMC announcement windows, used in a long-short sort. We implement that proxy with low confidence, as the library prefers a documented test over no test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code the scheduled FOMC statement dates (second day of each meeting) from 2015 through 2026, for example 2015-01-28, 2015-03-18, ..., including later scheduled meetings; ignore unscheduled moves such as 2020-03-03 and 2020-03-15. An event counts as completed at a month-end only if the next weekday after the FOMC date is on or before the decision date. Compute returns on the forex weekday calendar. Skip events where any currency's price is missing. If DOL variance across the events is zero, hold no positions. Break ties in beta by alphabetical order of currency code. With about 700 sessions of history, 16 events (about 2 years) fit comfortably.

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
      `python -m pipeline review fomc-fx-exposure-ls-antolindiaz-2026 --match yes` (or `--match no --note "..."`)
