# Weekend Hold on E-mini Index Futures (Friday Close to Monday Close) (`weekend-hold-equity-futures-ahmed-2021`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Assessment of Capital Market Efficiency in COVID-19 (Fakrul Ahmed, 2021). https://doi.org/10.24018/ejbmr.2021.6.3.839
- Found by: openalex (`doi:10.24018/ejbmr.2021.6.3.839#weekend-effect-on-equity-index-futures`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: Weekend effect on equity index futures: Long ES=F and NQ=F from Friday close to Monday close (or short Monday, long Friday), using daily rebalancing and weekday-specific positions.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The weekend (Friday close to Monday close) effect from the paper's anomaly section can be tested with ES=F and NQ=F daily settlements. It is a calendar rule distinct from the paper's momentum strategy. Only the abstract is available, so details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Engine executes at the next session's close. The Thursday decision (next session is Friday) opens the position at Friday close; the Friday decision sets weights to 0 and exits at Monday close. Determine 'next session is Friday' from the session calendar. On the last history date, where the next session is unknown, use the next weekday.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekend-hold-equity-futures-ahmed-2021 --match yes` (or `--match no --note "..."`)
