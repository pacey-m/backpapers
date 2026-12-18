# Combination of Moving Averages on S&P 500 Stocks (`cma-combination-ma-glabadanidis-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Timing the Market with a Combination of Moving Averages (Paskalis Glabadanidis, 2016). https://doi.org/10.1111/irfi.12107
- Found by: openalex (`doi:10.1111/irfi.12107`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a combination of moving-average rules applied to individual US stocks, which can be tested on point-in-time S&P 500 members with daily closes. The windows and weighting are my assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the columns with at least 200 non-NaN closes ending at the decision date. N is the count of such eligible stocks. Weights are f/N, never normalised to sum to 1. Return no change only if the targets are identical.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cma-combination-ma-glabadanidis-2016 --match yes` (or `--match no --note "..."`)
