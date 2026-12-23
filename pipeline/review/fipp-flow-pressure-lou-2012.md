# Expected Flow-Induced Price Pressure Decile Spread (`fipp-flow-pressure-lou-2012`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: A Flow-Based Explanation for Return Predictability (Dong Lou, 2012). https://doi.org/10.1093/rfs/hhs103
- Found by: openalex (`doi:10.1093/rfs/hhs103`); text used: open-access PDF (https://researchonline.lse.ac.uk/id/eprint/29310/1/A_Flow-Based_Explanation_for_Return_Predictability.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal (expected flow-induced price pressure) is built from quarterly mutual fund holdings, fund total net assets, fund flows and four-factor fund alphas, none of which a free daily price series can provide even approximately. Price-only proxies such as plain momentum would test a different idea.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fipp-flow-pressure-lou-2012 --match yes` (or `--match no --note "..."`)
