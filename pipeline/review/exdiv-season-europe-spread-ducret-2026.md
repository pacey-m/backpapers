# European Ex-Dividend Season Spread (Europe vs US) (`exdiv-season-europe-spread-ducret-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Price pressure around the ex-dividend date: Evidence from a period of dividend scarcity (Romain Ducret, Nicolas Eugster, Christophe Pérignon, Jean‐Philippe Weisskopf, 2026). https://doi.org/10.1016/j.jbef.2026.101295
- Found by: openalex (`doi:10.1016/j.jbef.2026.101295`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper needs ex-dividend dates, which free daily prices do not provide. A loose calendar proxy can still be tested: long European equities against US equities through the April-May ex-dividend peak, when European dividend demand is concentrated.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the calendar month of the decision date (April or May means in the window). Return weights {VGK: 0.5, SPY: -0.5} in the window and zeros otherwise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review exdiv-season-europe-spread-ducret-2026 --match yes` (or `--match no --note "..."`)
