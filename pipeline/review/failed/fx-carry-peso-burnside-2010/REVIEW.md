# G10 Currency Carry Trade (Peso Problem Paper) (`fx-carry-peso-burnside-2010`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Do Peso Problems Explain the Returns to the Carry Trade? (Craig Burnside, Martin Eichenbaum, Isaac Kleshchelski Y, Sergio Tavares Rebelo, 2010). https://doi.org/10.1093/rfs/hhq138
- Found by: openalex (`doi:10.1093/rfs/hhq138`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper studies the classic FX carry trade (long high-interest, short low-interest currencies), which can be tested directly with G10 currency pairs and the engine's interest-rate differences. Only the abstract was available, so details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each currency's rate versus USD from the pair rate differences. If USD ends up among the extremes, just skip it (no trade for it) and keep the other legs at 1/3 each. Long/short currency weights across the pairs should be netted per pair.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-carry-peso-burnside-2010 --match yes` (or `--match no --note "..."`)
