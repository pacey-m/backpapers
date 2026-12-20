# JSE Beginning-of-Month Days 2-3 via EZA (`bom-days-2-3-eza-darrat-2013`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Seasonal Anomalies: A Closer Look at the Johannesburg Stock Exchange (Ali F. Darrat, 2013). https://doi.org/10.7903/cmr.10629
- Found by: openalex (`doi:10.7903/cmr.10629#jse-beginning-of-month-days-2-3`); text used: abstract only (open-access PDF: HTTP 404 for https://cmr-journal.org/article/download/10629/pdf)
- One of several strategies in this paper: JSE beginning-of-month days 2-3: Long EZA only for the 2nd and 3rd trading days of each month (the paper's strong beginning-of-month effect), in cash otherwise, daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a beginning-of-month effect (trading days 2 and 3) in Johannesburg stocks, which can be tested with EZA (iShares MSCI South Africa ETF) as a daily calendar rule. The main entry is a weekday rule, so this one has a different signal and holding pattern.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Trading-day index counts NYSE sessions within the calendar month, starting at 1 for the first session. Target weight is 1.0 when the decision date is the 1st or 2nd session of its month, else 0. This gives a position from the close of day 1 to the close of day 3, collecting the returns of days 2 and 3 and costing two trades per month. If the history provides only one prior session in a month at the start, still compute the index from the dates present.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bom-days-2-3-eza-darrat-2013 --match yes` (or `--match no --note "..."`)
