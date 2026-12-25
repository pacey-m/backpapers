# Cross-Asset Futures Momentum Spread (12-1 Winners minus Losers) (`futures-xs-momentum-husodo-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Extended Fama-French Three Factor Model : Revisited (Zaäfri A. Husodo, Intan Nurul Awwaliyah, 2019). https://doi.org/10.21002/icmr.v10i2.11181
- Found by: openalex (`doi:10.21002/icmr.v10i2.11181#cross-asset-futures-momentum-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-asset futures momentum spread: Apply the 12-month, skip-one-month winners-minus-losers rule monthly to futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F), long the top 30% and short the bottom 30%.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's momentum factor (12-month return skipping the latest month, winners minus losers) can be applied to a cross-asset set of futures with daily settlement prices. This differs from the main entry in instruments and asset classes, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by grouping the history by calendar month and taking the last non-missing value per market; the last row is the current (decision) month. The signal is m.iloc[-2] / m.iloc[-13] - 1, so at least 13 monthly rows are needed. Return zero weights for all instruments not selected, so old positions are closed. Use a stable sort so ties follow the universe order. Gross exposure is exactly 2, so make sure floating-point rounding does not push the sum of absolute weights above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-xs-momentum-husodo-2019 --match yes` (or `--match no --note "..."`)
