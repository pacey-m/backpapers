# Agricultural Futures Return Predictability (1-Month Time-Series Momentum) (`ag-futures-predictability-tsmom-he-2014`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Contemporaneous and Asymmetric Properties in the Price-Volume Relationships in China's Agricultural Futures Markets (Ling‐Yun He, Sheng Yang, Wen‐Si Xie, Zhi-Hong Han, 2014). https://doi.org/10.2753/ree1540-496x5001s110
- Found by: openalex (`doi:10.2753/ree1540-496x5001s110`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says agricultural futures returns are predictable from past information, so I implemented a plain time-series momentum rule on the matching CME agricultural futures. The paper's volume signal cannot be used, since no volume data is available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the returns of the back-adjusted series (ratio of closes is fine for the 20-session return, but guard against non-positive values). Skip a market if it has fewer than 21 observations. Weekly decisions use the last NYSE session of the week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ag-futures-predictability-tsmom-he-2014 --match yes` (or `--match no --note "..."`)
