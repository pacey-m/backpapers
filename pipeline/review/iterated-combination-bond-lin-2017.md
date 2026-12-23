# Combination Forecast of Corporate Bond Excess Returns (`iterated-combination-bond-lin-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Forecasting Corporate Bond Returns with a Large Set of Predictors: An Iterated Combination Approach (Hai Lin, Chunchi Wu, Guofu Zhou, 2017). https://doi.org/10.1287/mnsc.2017.2734
- Found by: openalex (`doi:10.1287/mnsc.2017.2734`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The idea is to forecast corporate bond excess returns by combining many univariate predictor forecasts, and a price-only proxy can be built from ETFs and ^VIX with an equal-weighted combination.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only weekly observations whose next-week return is already known when fitting. If a regression is degenerate (zero predictor variance), skip that predictor. If fewer than 3 predictors are available, hold the previous weights. The ^VIX weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review iterated-combination-bond-lin-2017 --match yes` (or `--match no --note "..."`)
