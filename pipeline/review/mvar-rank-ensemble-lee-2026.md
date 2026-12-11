# Multi-View Asset Rotation: Rank-Combined Forecasts, Top 4 of 11 ETFs (`mvar-rank-ensemble-lee-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Multi-View Asset Rotation (MVAR): Combining Forecasts for Cross-Asset Allocation (Sungkyu Lee, 2026). https://doi.org/10.2139/ssrn.7770281
- Found by: ssrn (`doi:10.2139/ssrn.7770281`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The portfolio rule is fully price-based: rank 11 cross-asset ETFs monthly by combining the ranks of several return forecasts, then hold the top 4 in equal weight. The pretrained time-series foundation models cannot run in the engine, so the test uses simple forecasting models fitted inside the price window as stand-ins, and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns throughout. The current decision date counts as the latest month-end, even if the month's last session coincides with the end of the window. Ridge: solve (X'X + 10·I)β = X'y on the z-scored features with the intercept handled by centering (y is already cross-sectionally demeaned per month, but still fit an intercept by centering X and y). If a feature has zero standard deviation in training, set its z-score to 0. For the 63-session volatility feature, at least 63 daily returns must exist before month-end t, otherwise that row is unavailable. If no view is available (should not happen after warm-up), fall back to ranking by 12-month log return. If fewer than 4 assets have valid prices, split the weight equally among those that do. Rank direction: higher forecast = better = higher rank number.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mvar-rank-ensemble-lee-2026 --match yes` (or `--match no --note "..."`)
