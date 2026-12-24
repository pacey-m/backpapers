# Foreign IPO Governance Bundles and Valuation Premiums (`foreign-ipo-governance-bundles-bell-2013`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Corporate Governance and Investors' Perceptions of Foreign IPO Value: An Institutional Perspective (R. Greg Bell, Igor V. Filatotchev, Ruth V. Aguilera, 2013). https://doi.org/10.5465/amj.2011.0146
- Found by: openalex (`doi:10.5465/amj.2011.0146`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/6764/5/AMJ_2011_0146_R4_CRO.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a cross-sectional fuzzy-set (fs/QCA) study of how governance bundles relate to foreign IPO price premiums, using hand-collected prospectus data. It gives no tradable rule, and any version of it would need firm-level governance and offer-price data that no free daily price series provides.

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
      `python -m pipeline review foreign-ipo-governance-bundles-bell-2013 --match yes` (or `--match no --note "..."`)
