# G10 FX Carry Switched Off in High Global FX Volatility (`vol-gated-fx-carry-filippou-2026`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Economic Fundamentals and Short-Run Exchange Rate Prediction: A Machine-Learning Perspective (Ilias Filippou, David E. Rapach, Mark Taylor, Guofu Zhou, 2026). https://doi.org/10.1017/s0022109026103391
- Found by: openalex (`doi:10.1017/s0022109026103391`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/CDC0098EA9A18DB84D02F84899711227/S0022109026103391a.pdf/div-class-title-economic-fundamentals-and-short-run-exchange-rate-prediction-a-machine-learning-perspective-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's ML forecasts need macro, text and FX-liquidity data that free prices cannot supply. Its main economic finding, that carry works in calm FX markets and breaks down when global FX volatility spikes, can be tested with G10 currency pairs, their interest differentials and a price-based global FX volatility measure. We test that finding as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rate difference is for the pair BASE_QUOTE, base minus quote. For USD_XXX the foreign currency's yield minus the US yield is the negative of the pair difference. Compute GVOL daily over weekdays, then use a rolling 21-day mean, and compare the latest value to the 75th percentile of that rolling series over the last 520 weekdays (if history is under 260 weekdays, hold cash). Net the weights per pair (the nine pairs are all USD-based, so there is no netting problem). Return all zeros when gated.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vol-gated-fx-carry-filippou-2026 --match yes` (or `--match no --note "..."`)
