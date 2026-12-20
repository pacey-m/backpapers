# Interest-Rate-Phase Allocation Across US Unlisted Real Estate Sectors (`rate-phase-unlisted-re-allocation-lin-2026`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Portfolio Asset Allocation Strategy for US Unlisted Sector-Specific Real Estate Across Interest Rate Cycles (Yu-Cheng Lin, Jufri B Marzuki, Chyi Lin Lee, 2026). https://doi.org/10.3390/buildings16020308
- Found by: openalex (`doi:10.3390/buildings16020308`); text used: open-access PDF (https://www.mdpi.com/2075-5309/16/2/308/pdf?version=1768122985), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's results are ex-post mean-downside-risk optimisations over quarterly MSCI/PREA unlisted retail, residential, industrial and office real estate indices. Those indices are proprietary and no listed ETF reproduces them, so no free daily price series can stand in for the core data. The paper also gives no ex-ante rule for detecting rate phases or setting weights.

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
      `python -m pipeline review rate-phase-unlisted-re-allocation-lin-2026 --match yes` (or `--match no --note "..."`)
