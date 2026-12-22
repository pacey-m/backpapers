# Composite of Price-Based Published Stock Predictors (Long-Short S&P 500) (`price-predictor-composite-mclean-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Does Academic Research Destroy Stock Return Predictability? (R. David McLean, Jeffrey Pontiff, 2016). https://doi.org/10.1111/jofi.12365
- Found by: openalex (`doi:10.1111/jofi.12365`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper studies 97 published cross-sectional predictors. Only the price-based ones can be tested, so I build an equal-weight composite of price-only anomalies on point-in-time S&P 500 members. Only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rank with NaNs dropped. Use the month-end close at the decision date. Quintile size = floor(0.2*N), at least 1. Weights are renormalised so longs sum to +1 and shorts to -1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-predictor-composite-mclean-2016 --match yes` (or `--match no --note "..."`)
