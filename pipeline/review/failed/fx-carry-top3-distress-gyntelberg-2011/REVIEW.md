# G10 FX Carry Basket (Top 3 vs Bottom 3), Tested Through Distress Periods (`fx-carry-top3-distress-gyntelberg-2011`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the widely practised G10 FX carry strategy, which can be tested directly with currency pairs and their interest-rate differences. Only the abstract is available, so details are filled in with standard choices and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Map each currency's rate gap to USD carefully by pair orientation. If a month has fewer than 6 valid rates, hold the previous weights. The target weight of currency c in the book equals the pair weight for xxx_USD pairs and the negative of it for USD_xxx pairs.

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
      `python -m pipeline review fx-carry-top3-distress-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
