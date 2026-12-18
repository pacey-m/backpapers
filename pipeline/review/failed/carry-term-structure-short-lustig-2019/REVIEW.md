# G10 Currency Carry at the Short End (Term Structure Baseline) (`carry-term-structure-short-lustig-2019`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: The Term Structure of Currency Carry Trade Risk Premia (Hanno N. Lustig, Andreas Stathopoulos, Adrien Verdelhan, 2019). https://doi.org/10.1257/aer.20180098
- Found by: openalex (`doi:10.1257/aer.20180098`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its baseline is the classic currency carry trade (long high-rate and short low-rate currencies), which can be tested directly with G10 pairs and their interest-rate differences. The bond-maturity extension needs foreign long-term bond yields, which the engine does not provide.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's per-pair annual interest-rate difference on the decision date. For ties, break by pair order. Weights must sum in absolute value to 2.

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
      `python -m pipeline review carry-term-structure-short-lustig-2019 --match yes` (or `--match no --note "..."`)
