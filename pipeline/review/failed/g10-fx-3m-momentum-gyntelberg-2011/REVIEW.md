# G10 FX 3-Month Cross-Sectional Momentum vs USD (`g10-fx-3m-momentum-gyntelberg-2011`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress#g10-fx-3-month-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 FX 3-month momentum: Monthly, rank the nine G10 currencies against USD by trailing 3-month return. Go long the top 3 and short the bottom 3 with equal weights, using G10 currency pairs.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes G10 FX momentum, a distinct signal from carry, and it can be built directly with the engine's G10 currency pairs. Several details are unstated and have been filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use sign flipping for USD_xxx pairs when ranking. Weights for those pairs are negative when the currency is ranked long. Skip the rebalance until at least 63 sessions of history exist.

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
      `python -m pipeline review g10-fx-3m-momentum-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
