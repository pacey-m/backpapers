# Day-of-the-Week Effect in Currencies (Long Early Week, Short Late Week) (`fx-weekday-kumar-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Do the calendar anomalies still exist? Evidence from Indian currency market (Satish Kumar, Rajesh Pathak, 2016). https://doi.org/10.1108/mf-05-2015-0146
- Found by: openalex (`doi:10.1108/mf-05-2015-0146`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The day-of-the-week rule needs only daily exchange rates and the calendar. The rupee is not available, so it is tested as a loose G10 proxy with another currency standing in for INR.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the weekday of the decision date itself (pandas dayofweek): 0, 3, 4 give the long position; 1, 2 give the short position. Every weekday is a session in the forex calendar, so no holiday handling is needed. Return the full target weights on every call. No warm-up history is required.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-weekday-kumar-2016 --match yes` (or `--match no --note "..."`)
