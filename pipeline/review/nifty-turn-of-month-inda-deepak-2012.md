# Nifty Turn-of-the-Month Effect via INDA (`nifty-turn-of-month-inda-deepak-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: SEASONALITY AND SENSITIVITY OF NSE NIFTY - AN ECONOMETRIC ANALYSIS (Raj S. N. Deepak, N. S. M. Viswanath, 2012). https://eprints.manipal.edu/146460/
- Found by: openalex (`title:seasonality and sensitivity of nse nifty an econometric analysis`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports turn-of-month, day-of-week, holiday and intra-month seasonality in the NSE Nifty. The turn-of-month effect can be implemented with daily closes of an India ETF (INDA).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the NYSE session calendar to count sessions within each month. Weight is 1.0 from the second-to-last session of the month through the 1st session of the new month, and 0 from the 2nd session onward, so that the fills cover the last session's close to the 3rd session's close. The engine fills one session late; verify the window against it. No shorts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review nifty-turn-of-month-inda-deepak-2012 --match yes` (or `--match no --note "..."`)
