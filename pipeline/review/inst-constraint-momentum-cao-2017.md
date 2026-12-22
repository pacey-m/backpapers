# Momentum Conditioned on Institutional Overweight Constraints (`inst-constraint-momentum-cao-2017`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Institutional Investment Constraints and Stock Prices (Jie Cao, Bing Han, Qinghai Wang, 2017). https://doi.org/10.1017/s0022109017000102
- Found by: openalex (`doi:10.1017/s0022109017000102`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/A4D2ECA903980CB2306DF7F593B2B430/S0022109017000102a.pdf/div-class-title-institutional-investment-constraints-and-stock-prices-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal, institutions' overweight ratio and residual institutional ownership, is built from quarterly 13F holdings data, and no free daily price series can approximate it. The earnings-surprise variant also needs analyst forecasts.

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
      `python -m pipeline review inst-constraint-momentum-cao-2017 --match yes` (or `--match no --note "..."`)
