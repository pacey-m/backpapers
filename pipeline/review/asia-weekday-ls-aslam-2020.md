# Emerging Asia Day-of-the-Week Long-Short (Long Wed/Fri, Short Mon) (`asia-weekday-ls-aslam-2020`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Risk-adjusted and Bonferroni-adjusted seasonality in emerging Asian stock markets (Faheem Aslam, Bilal Ahmed Memon, Khurrum Shahzad Mughal, 2020). https://doi.org/10.20885/ejem.vol12.iss1.art7
- Found by: openalex (`doi:10.20885/ejem.vol12.iss1.art7`); text used: open-access PDF (https://journal.uii.ac.id/JEP/article/download/14509/10120), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper documents day-of-the-week return patterns in emerging Asian indices (for example negative Monday and positive Wednesday and Friday). A long-short weekday rule on Asian country ETFs can be built from daily closes, with the weekday choices and ETF proxies filled in as assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Timing is the tricky part: make sure the weight held between the close of day t-1 and the close of day t equals the sign for the weekday of day t. Given next-session fills, weights decided on d earn the d+1 to d+2 return, hence use the weekday of session d+2 (derive it from the calendar: the next-next NYSE session date; if the history lacks future dates, use a weekday-cycle approach: Monday decision -> Wed target, Tue -> Thu, Wed -> Fri, Thu -> Mon (next week), Fri -> Tue). Ignore holiday shifts beyond this mapping.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review asia-weekday-ls-aslam-2020 --match yes` (or `--match no --note "..."`)
