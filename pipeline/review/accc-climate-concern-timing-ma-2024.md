# Climate Change Concern Index Mean-Variance Market Timing (`accc-climate-concern-timing-ma-2024`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Dissecting climate change risk and financial market instability: Implications for ecological risk management (Feng Ma, Jiawei Cao, Yizhi Wang, Samuel Alexandre Vigne, Dayong Dong, 2024). https://doi.org/10.1111/risa.14265
- Found by: openalex (`doi:10.1111/risa.14265`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/risa.14265)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the aggregate climate change concern (ACCC) index, which is built from climate-related attention and text data that no free daily price series can supply or approximate. Only the abstract was available.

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
      `python -m pipeline review accc-climate-concern-timing-ma-2024 --match yes` (or `--match no --note "..."`)
