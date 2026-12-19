# Price-Contingent Sector Tilt (Uninformed Investor Proxy) (`price-contingent-sector-tilt-biais-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Equilibrium Asset Pricing and Portfolio Choice Under Asymmetric Information (Bruno Biais, Peter L. Bossaerts, Chester S. Spatt, 2010). https://doi.org/10.1093/rfs/hhp113
- Found by: openalex (`doi:10.1093/rfs/hhp113`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/article-pdf/23/4/1503/24430197/hhp113.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes a price-contingent tilt of a market portfolio on past price information, which I implement as a dollar-neutral cross-sectional sector tilt based on past returns. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes. The signal is close[t-1m]/close[t-12m]-1. Skip the month if fewer than 13 month-end observations exist. Weights = (r - mean(r)) / sum(|r - mean(r)|).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-contingent-sector-tilt-biais-2010 --match yes` (or `--match no --note "..."`)
