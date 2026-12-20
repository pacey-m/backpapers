# Cross-Asset Futures 6-Month Sign Momentum (`xasset-futures-sign-mom6-lekhal-2020`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Does the Adaptive Market Hypothesis explain the evolution of emerging markets efficiency? Evidence from the Moroccan financial market (Mostafa Lekhal, Ahmed El Oubani, 2020). https://doi.org/10.1016/j.heliyon.2020.e04429
- Found by: openalex (`doi:10.1016/j.heliyon.2020.e04429#cross-asset-futures-time-series-momentum`); text used: abstract only (open-access PDF: HTTP 403 for http://www.cell.com/article/S2405844020312731/pdf)
- One of several strategies in this paper: Cross-asset futures time-series momentum: Apply the same 6-month sign momentum rule monthly to equity index, Treasury, energy, metals and currency futures (ES, NQ, ZN, CL, GC, 6E, 6J), long or short with equal risk slices.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's momentum idea (sign of past 6-month return) can be applied as a time-series rule to liquid CME futures across asset classes, a different market from the paper's Moroccan index. The detailed rules are not available, so standard choices are used.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 126 sessions for 6 months. If a future has fewer than 127 observations or zero vol, give it weight 0. Slices are fixed at 1/7 of target vol each, even if some signals are zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review xasset-futures-sign-mom6-lekhal-2020 --match yes` (or `--match no --note "..."`)
