# G10 Currency Carry from the Uncovered Interest Parity Violation (`fx-carry-uip-violation-bansal-2012`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: A Long-Run Risks Explanation of Predictability Puzzles in Bond and Currency Markets (Ravi Bansal, Ivan Shaliastovich, 2012). https://doi.org/10.1093/rfs/hhs108
- Found by: openalex (`doi:10.1093/rfs/hhs108`); text used: open-access PDF (https://red-files-public.s3.amazonaws.com/meetpapers/2012/paper_778.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mainly a structural model, but it documents that high-interest-rate currencies tend to appreciate (the forward-premium puzzle), which gives a tradable G10 carry rule. The paper's bond-uncertainty signals need survey data and are not testable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Interest-rate difference is read on the decision date for each pair as base minus quote. Sign conversion: score for XXX_USD = diff; for USD_XXX = -diff. Pair weight for USD_XXX = -(currency exposure). With ties, break by alphabetical order. Execute at next session as per the engine.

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
      `python -m pipeline review fx-carry-uip-violation-bansal-2012 --match yes` (or `--match no --note "..."`)
