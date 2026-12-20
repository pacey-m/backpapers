# Emerging Market ETF Time-Series Momentum (AMH-inspired) (`em-frontier-tsmom-lekhal-2020`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Does the Adaptive Market Hypothesis explain the evolution of emerging markets efficiency? Evidence from the Moroccan financial market (Mostafa Lekhal, Ahmed El Oubani, 2020). https://doi.org/10.1016/j.heliyon.2020.e04429
- Found by: openalex (`doi:10.1016/j.heliyon.2020.e04429`); text used: abstract only (open-access PDF: HTTP 403 for http://www.cell.com/article/S2405844020312731/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes momentum trading rules on the Moroccan MASI index, whose time-varying profits are the paper's practical test. MASI cannot be traded with free Yahoo data, so I implement a time-series momentum rule on a basket of long-history emerging-market ETFs, working from the abstract only. The unavailable FM ticker is replaced with EZA, TUR and EWZ.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use a 126 trading-day lookback on adjusted closes at month-end. Weights are +/-0.25 each; if an ETF lacks 127 prices, give it weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review em-frontier-tsmom-lekhal-2020 --match yes` (or `--match no --note "..."`)
