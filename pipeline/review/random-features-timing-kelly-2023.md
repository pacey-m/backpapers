# Virtue of Complexity: Random-Feature Ridge Market Timing (`random-features-timing-kelly-2023`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Virtue of Complexity in Return Prediction (Bryan Kelly, Semyon Malamud, Kangying Zhou, 2023). https://doi.org/10.1111/jofi.13298
- Found by: openalex (`doi:10.1111/jofi.13298`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core idea (a ridge regression on thousands of random Fourier features, with far more parameters than observations, used to time the market) can be approximated with price-only predictors on SPY. The Goyal-Welch macro predictors are not available, so this is a loose proxy and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only numpy. Month-end observations come from the last session of each calendar month in the daily index. Skip the last month's target when training. If var_m is 0 or the forecast is NaN, hold SHY. Keep the random matrix deterministic (np.random.default_rng(42)).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review random-features-timing-kelly-2023 --match yes` (or `--match no --note "..."`)
