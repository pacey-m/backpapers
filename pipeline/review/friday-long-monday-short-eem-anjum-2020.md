# Friday-Long, Monday-Short Weekday Pattern on an Emerging Markets ETF (`friday-long-monday-short-eem-anjum-2020`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Impact of market anomalies on stock exchange: a comparative study of KSE and PSX (Sadia Anjum, 2020). https://doi.org/10.1186/s43093-019-0006-4
- Found by: openalex (`doi:10.1186/s43093-019-0006-4`); text used: open-access PDF (https://fbj.springeropen.com/track/pdf/10.1186/s43093-019-0006-4), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's tradable finding is a day-of-week pattern (highest Friday returns, lowest Monday returns). It can be tested with daily closes on a liquid emerging-markets ETF, because Pakistani stocks are not available. The previous ticker FM has no Yahoo data, so it is replaced by EEM.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights depend on the weekday of the decision date: Wednesday +1, Thursday -1, all other days 0. Because fills occur at the next session's close, the Wednesday decision yields a position over Thursday close to Friday close, and the Thursday decision yields a short over Friday close to Monday close. The Friday decision sets weight 0 (fills at Monday close).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review friday-long-monday-short-eem-anjum-2020 --match yes` (or `--match no --note "..."`)
