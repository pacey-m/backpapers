# Text-Based Industry Momentum (TNIC peer returns) (`text-industry-momentum-hoberg-2018`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Text-Based Industry Momentum (Gerard Hoberg, Gordon M. Phillips, 2018). https://doi.org/10.1017/s0022109018000479
- Found by: openalex (`doi:10.1017/s0022109018000479`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/6E04891A7AD30C24C21CBDE37EC06BF4/S0022109018000479a.pdf/div-class-title-text-based-industry-momentum-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the average past return of each stock's text-based (TNIC) product-market peers, built from 10-K business-description text and sales data. No free daily price series can supply or approximate those peer links, and swapping in SIC or return-correlation peers would test a different idea.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.777, annual return: None, annual vol: None
- Where: Table 11 Panel B, TNIC-3 momentum, equal-weighted quintile long-short, all months 1997-2012, raw return Sharpe ratio (0.857 for the residual return). The high-disparity quintile version in Panel A has a raw Sharpe of 1.432.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review text-industry-momentum-hoberg-2018 --match yes` (or `--match no --note "..."`)
