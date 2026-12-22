# Nifty Weekday Effect: Long INDA on Wednesday and Friday Sessions (`wed-fri-weekday-inda-deepak-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: SEASONALITY AND SENSITIVITY OF NSE NIFTY - AN ECONOMETRIC ANALYSIS (Raj S. N. Deepak, N. S. M. Viswanath, 2012). https://eprints.manipal.edu/146460/
- Found by: openalex (`title:seasonality and sensitivity of nse nifty an econometric analysis#nifty-weekday-effect-via-inda`); text used: abstract only (no open full text)
- One of several strategies in this paper: Nifty weekday effect via INDA: Long INDA only on the weekdays with the highest historical mean return (assume Friday close to Monday close excluded; hold Wednesday and Friday sessions), daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The weekday-effect rule (long only on Wednesday and Friday sessions) can be tested with INDA daily closes. It is a calendar signal, distinct from the turn-of-month main entry. Details come from the abstract and the task note, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
INDA's daily history starts in 2012, so there is enough warm-up. Use the weekday of the decision date (Mon=0). Weights: Mon 1, Tue 0, Wed 1, Thu 0, Fri 0. This gives the position from Tuesday close to Wednesday close and from Thursday close to Friday close. If a holiday removes a session, simply follow the weekday of each available session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review wed-fri-weekday-inda-deepak-2012 --match yes` (or `--match no --note "..."`)
