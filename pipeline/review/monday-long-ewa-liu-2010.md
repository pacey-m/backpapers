# Monday Effect in Australian Equities (EWA) (`monday-long-ewa-liu-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Day-of-the-week effects: another evidence from top 50 Australian stocks (Benjamín Liu, Bin Li, 2010). http://hdl.handle.net/10072/35064
- Found by: openalex (`title:day of the week effects another evidence from top 50 australian stocks`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract points to a testable Monday (weekend-reversal) effect, strongest in Australian materials and energy stocks. It can be tested with a long-Monday rule on the US-listed Australia ETF (EWA), with the details filled in by assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday from the decision date index. Thursday decision gives weight 1 (fills Friday close). Friday decision gives weight 0 (fills Monday close). If Friday is a holiday, the Thursday is the last session of the week: hold from that close to the next session's close. In all cases enter at the close of the last session of the week and exit at the close of the first session of the next week. Concretely: on the second-to-last session of each week set 1, on the last session set 0, otherwise 0. The rebalance is daily.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-long-ewa-liu-2010 --match yes` (or `--match no --note "..."`)
