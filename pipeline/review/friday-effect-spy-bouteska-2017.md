# Friday Effect Held Only Through Friday (SPY) (`friday-effect-spy-bouteska-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Financial market anomalies: evidence from Tunisia stock market (Ahmed Bouteska, Boutheina Regaieg, 2017). https://doi.org/10.18488/journal.1007/2017.7.9/1007.9.238.250
- Found by: openalex (`doi:10.18488/journal.1007/2017.7.9/1007.9.238.250`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports a positive Friday effect in the Tunisian index. The Tunisian market is unavailable, but a Friday-only holding rule can be tested on US equities with daily closes. Details come from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights decided on date t take effect at the close of t+1. Work in sessions per calendar week: for each week, find its last session F. On the decision date at session F-2 return weight 1.0, on the decision date at F-1 return 0, otherwise 0. If the week has fewer than 3 sessions, skip it. Only the sessions visible in history up to the decision date can be used, so determine F from the calendar (the next NYSE sessions are weekdays that are not holidays); a simple approximation is that Wednesday decides entry and Thursday decides exit, and on holiday weeks use the weekday rule above best-effort.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review friday-effect-spy-bouteska-2017 --match yes` (or `--match no --note "..."`)
