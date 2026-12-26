# Machine-Learned Relative Allocation Across Nine Asset Classes (`multiverse-ml-allocation-battistella-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Inside Schrödinger’s Box: The Multiverse of Multi-Asset Backtesting (Arnaud Battistella, Jean-Charles Bertrand, Guillaume Coqueret, Nicholas McLoughlin, 2026). https://doi.org/10.3905/jpm.2026.106
- Found by: openalex (`doi:10.3905/jpm.2026.106`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes signal-based allocation across nine asset classes, with machine learning predictions improving risk-adjusted returns most often, and this can be tested with liquid ETFs and a simple regression on price features. Instruments, predictors, model and weighting are not given, so they are documented assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only rows where all nine ETFs have prices. Compute features on the full price frame, then select the training sessions by integer position counting back from the last row: the first training position is n-1-21, stepping by -5 while the position is at least 252. If a feature has zero cross-sectional standard deviation at a session, set its standardised values to 0. The number of observations in lambda is the number of pooled rows (training dates times 9). Break ties in predictions by universe order (stable sort).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review multiverse-ml-allocation-battistella-2026 --match yes` (or `--match no --note "..."`)
