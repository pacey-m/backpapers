# Islamic Calendar: Long Turkey During Ramadan (`ramadan-turkey-islamic-calendar-almudhaf-2012`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The Islamic Calendar Effects: Evidence from Twelve Stock Markets (Fahad W. Almudhaf, 2012). https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2131202
- Found by: openalex (`title:the islamic calendar effects evidence from twelve stock markets`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar effect, positive returns during Ramadan in Turkey, Jordan, Kuwait and Pakistan. It can be traded by holding a Turkey ETF only during Ramadan, with the dates taken from the tabular Islamic calendar.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hardcode the Ramadan table for 2017-2026 (2017: May 27-Jun 24) or implement the tabular Islamic calendar. Enter on the last session before the start date so the position is held from the first Ramadan session, and exit on the last Ramadan session. Hold between signals (position persists); flat otherwise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-turkey-islamic-calendar-almudhaf-2012 --match yes` (or `--match no --note "..."`)
