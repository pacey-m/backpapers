# G10 Currency Carry from Interest-Rate Differentials (international term structure model) (`g10-carry-termstructure-bauer-2012`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: An International Dynamic Term Structure Model with Economic Restrictions and Unspanned Risks (Gregory H. Bauer, Antonio Diez de los Ríos, 2012). https://doi.org/10.34989/swp-2012-5
- Found by: openalex (`doi:10.34989/swp-2012-5`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives no trading rule, but it ties forward-curve risk premia to carry-trade fundamentals and maximal Sharpe ratios in G10 currencies. The closest testable rule is a G10 FX carry strategy. I implemented it from the abstract only, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Interest-rate difference convention is base minus quote. For USD_XXX pairs, flip the sign when ranking and flip the position sign when assigning weights. Rank ties are broken alphabetically by pair name.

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
      `python -m pipeline review g10-carry-termstructure-bauer-2012 --match yes` (or `--match no --note "..."`)
