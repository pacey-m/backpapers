# Corporate Bond Momentum on Credit ETFs (Long-Short) (`credit-etf-momentum-ls-jostova-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Momentum in Corporate Bond Returns (Gergana Jostova, Stanislava Nikolova, Alexander Philipov, Christof W. Stahel, 2013). https://doi.org/10.1093/rfs/hht022
- Found by: openalex (`doi:10.1093/rfs/hht022`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes cross-sectional momentum in corporate bonds, which can be approximated with a long-short rank on liquid credit and bond ETFs; the bond-level data is not free, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes; the formation return is close[t-1 month-end]/close[t-7 month-ends]-1. Ties broken by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review credit-etf-momentum-ls-jostova-2013 --match yes` (or `--match no --note "..."`)
