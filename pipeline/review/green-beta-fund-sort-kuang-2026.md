# Hedge Fund Green Beta Quintile Sort (`green-beta-fund-sort-kuang-2026`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Are the Hedges of Funds Green? (Huan Kuang, Bing Liang, Mila Getmansky Sherman, Tianyi Qu, 2026). https://doi.org/10.1017/s0022109026103457
- Found by: openalex (`doi:10.1017/s0022109026103457`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0C784745917FFC5893047161176918A1/S0022109026103457a.pdf/div-class-title-are-the-hedges-of-funds-green-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's only portfolio-style test sorts individual hedge funds into quintiles by a return-based green beta. This needs monthly hedge fund return databases (TASS, HFR, CISDM) and the Pastor-Stambaugh-Taylor green factor, and no free daily price series can stand in for either. The rest of the paper is panel regressions, not a trading rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review green-beta-fund-sort-kuang-2026 --match yes` (or `--match no --note "..."`)
