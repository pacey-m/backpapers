# G10 Currency Momentum (Political-Risk Paper Baseline) (`g10-fx-momentum-political-filippou-2014`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Global Political Risk and Currency Momentum (Ilias Filippou, Arie Eskenazi Gozluklu, Mark Taylor, 2018). https://doi.org/10.1017/s0022109018000686
- Found by: openalex (`doi:10.1017/s0022109018000686`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core idea is currency momentum (winners minus losers) in G10 currencies. The political-risk conditioning needs a measure that free prices cannot supply, but the underlying long-short momentum strategy is testable with G10 currency pairs, so I implement that from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use weekday sessions; 21-session lookback on pair prices taken at the last session of each month. Convert pair returns to currency-vs-USD strength with the sign flip for USD_XXX pairs. Weights: +1/6 or -1/6 per selected currency, mapped to the pair with the sign flipped for USD_XXX. Total gross = 1.0.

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
      `python -m pipeline review g10-fx-momentum-political-filippou-2014 --match yes` (or `--match no --note "..."`)
