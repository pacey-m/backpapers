# Turkish Day-of-the-Week Effect: Long Friday, Short Monday (TUR ETF) (`weekday-fri-mon-tur-abdioglu-2013`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Seasonal Anomalies in Istanbul Stock Exchange (Zehra Abdioğlu, Nurdan Değirmenci, 2013). https://econpapers.repec.org/RePEc:ris:buecrj:0126
- Found by: openalex (`title:seasonal anomalies in istanbul stock exchange`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports a day-of-the-week effect in Turkish stocks, which can be tested on the iShares MSCI Turkey ETF (TUR) with daily closes. Only the abstract is available, so the direction of the effect is assumed from the usual weekday pattern (weak Monday, strong Friday).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Engine executes at next session's close, so a weight returned on date t earns the return from the close of t+1 to the close of t+2. To earn Friday's return (Thursday close to Friday close), the position must be entered at Thursday's close, so decide it on Wednesday. For Monday's short (Friday close to Monday close), decide on Thursday and hold it through to Monday. Returning weights: Wednesday decision +1, Thursday decision -1, Friday decision 0, Monday and Tuesday decision 0. The effect is long from the Thursday close to the Friday close, then short from the Friday close to the Monday close. Check the exact weekday offsets against the engine's timing convention.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-fri-mon-tur-abdioglu-2013 --match yes` (or `--match no --note "..."`)
