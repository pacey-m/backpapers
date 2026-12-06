# Winner/Loser Classification with a Smoothed Multinomial Logit on Return Anomalies (`winner-loser-logit-rihtamo-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Predicting Winner and Loser Stocks: A Classification Approach to Return‐Based Anomalies (Roope Rihtamo, Matthijs Lof, Henri Nyberg, 2026). https://doi.org/10.1002/for.70247
- Found by: openalex (`doi:10.1002/for.70247`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. Only the abstract is available. The core idea can be built from S&P 500 member prices: classify stocks as future winners or losers with a cross-sectional multinomial logit on return-based anomaly signals, average the coefficients over recent months, and go long predicted winners and short predicted losers.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Total lookback needed is about 9 months of training plus 252 sessions for momentum, roughly 450 sessions; request about 470. Membership at past month-ends: if the engine only gives current members, use the stocks with prices at both training dates within the given columns, and note this. Implement the multinomial logit Newton step in numpy with 2 equations x 5 parameters (a 10x10 Hessian). If a fit fails (NaN or singular), skip that month. The decile cutoff for labels uses the return quantiles of that month's cross-section. Deterministic tie-breaking when ranking: sort by score, then by ticker.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: weights_sane: 2017-12-28: weights() raised ValueError: assignment destination is read-only | deterministic: 2017-12-28: weights() raised ValueError: assignment destination is read-only | no_input_mutation: weights() raised ValueError: assignment destination is read-only

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review winner-loser-logit-rihtamo-2026 --match yes` (or `--match no --note "..."`)
