# November Effect in Indian Equities (INDA) (`november-effect-inda-siddiqui-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Market Efficiency and Anomalies: Evidences from S&P CNX NIFTY (Taufeeque Ahmad Siddiqui, Isha Narula, 2013). https://doi.org/10.1177/0972262913496728
- Found by: openalex (`doi:10.1177/0972262913496728`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract, the main actionable finding is a positive November effect in the Nifty. It can be tested by holding an India equity ETF only during November.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the month of the decision date: if it is October and it is the last session of the month, target INDA=1; otherwise target 0. This works even if the engine presents only month-end dates.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review november-effect-inda-siddiqui-2013 --match yes` (or `--match no --note "..."`)
