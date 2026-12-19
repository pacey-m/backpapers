# Municipal Market-Discount Bond Yield Premium (`muni-market-discount-yield-ang-2010`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Taxes on Tax‐Exempt Bonds (Andrew Ang, Vineer Bhansali, Yuhang Xing, 2010). https://doi.org/10.1111/j.1540-6261.2009.01545.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2009.01545.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is mainly an empirical pricing study. Its one tradable idea is to hold market-discount municipal bonds, which yield about 25 bp more than comparable tax-free bonds, and that needs CUSIP-level municipal bond trade and yield data that free daily ETF prices cannot supply.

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
      `python -m pipeline review muni-market-discount-yield-ang-2010 --match yes` (or `--match no --note "..."`)
