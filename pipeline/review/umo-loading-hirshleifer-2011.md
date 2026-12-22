# Financing-Based Misvaluation Factor (UMO) and UMO Loading Sort (`umo-loading-hirshleifer-2011`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: A Financing-Based Misvaluation Factor and the Cross-Section of Expected Returns (David A. Hirshleifer, Danling Jiang, 2011). https://doi.org/10.1093/rfs/hhq063
- Found by: openalex (`doi:10.1093/rfs/hhq063`); text used: open-access PDF (https://mpra.ub.uni-muenchen.de/20636/2/MPRA_paper_20636.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal (UMO, long repurchasing firms and short issuing firms, and each stock's loading on it) requires SDC/Compustat/CRSP equity and debt issuance and repurchase event data, which no free daily price series can supply, even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.11, annual vol: None
- Where: Table II Panel A: UMO factor mean return 0.93% per month (over 11% per year), monthly Sharpe 0.30, July 1972 to December 2008. This is the factor itself, not the loading-sort strategy.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review umo-loading-hirshleifer-2011 --match yes` (or `--match no --note "..."`)
