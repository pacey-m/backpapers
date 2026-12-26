# Size/Value Rotation from Combined Return Forecasts (`component-rotation-kong-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Predicting Market Components Out of Sample: Asset Allocation Implications (Aiguo Kong, David E. Rapach, Jack Strauss, Guofu Zhou, 2011). https://doi.org/10.3905/jpm.2011.37.4.029
- Found by: openalex (`doi:10.3905/jpm.2011.37.4.029`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a component-rotation strategy driven by combination forecasts of size/value portfolio returns. It can be approximated with style ETFs, lagged returns and market-based economic predictors, all available daily and free.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group daily closes by calendar month and take the last non-missing value; the decision date is the last session of the current month, so the current month counts as complete. The first month in the window has no return (no prior month-end), and its SPY variance may be partial, so drop that first month from the regressions. Forward-fill ^TNX and ^IRX over missing days before sampling. Use the yield levels as quoted, with no rescaling needed. Count the 24-pair minimum on complete pairs. Break ranking ties by the order IWF, IWB, IWD, IWO, IWM, IWN.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review component-rotation-kong-2011 --match yes` (or `--match no --note "..."`)
