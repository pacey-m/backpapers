# Cross-Asset Futures Rotation on Combined Lagged-Return Forecasts (`futures-combo-rotation-kong-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Predicting Market Components Out of Sample: Asset Allocation Implications (Aiguo Kong, David E. Rapach, Jack Strauss, Guofu Zhou, 2011). https://doi.org/10.3905/jpm.2011.37.4.029
- Found by: openalex (`doi:10.3905/jpm.2011.37.4.029#cross-asset-futures-forecast-combination-rotation`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-asset futures forecast-combination rotation: Each month, forecast next-month returns of ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F and 6J=F by averaging one-variable regressions on each market's lagged monthly return. Go long the markets with the highest combined forecasts and short those with the lowest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested rule needs only monthly returns of eight listed futures, so it can be built directly from daily settlement prices. It applies the paper's forecast-combination idea to other asset classes, so it is distinct from the equity component-rotation entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by grouping the history by calendar year-month and taking the last non-missing close in each. The decision date is the last session of its month. The first month in the window may be partial, but its last close is still a valid month-end. Drop months where any of the eight markets lacks a return, so all regressions use the same aligned rows. The pair count is the number of (s, s+1) rows with s+1 no later than the current month, and the latest return r(t) is used only to forecast. If a predictor has zero variance, set b = 0 and a = the mean of the target. Break ranking ties by the order of the instrument list (stable sort). Make sure the sum of absolute weights does not exceed 2 because of floating-point rounding, for example by using 0.333333 per position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-combo-rotation-kong-2011 --match yes` (or `--match no --note "..."`)
