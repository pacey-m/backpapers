# G10 Currency Momentum (Winners minus Losers) (`fx-momentum-politicalrisk-filippou-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Global Political Risk and Currency Momentum (Ilias Filippou, Arie Eskenazi Gozluklu, Mark Taylor, 2018). https://doi.org/10.1017/s0022109018000686
- Found by: openalex (`doi:10.1017/s0022109018000686`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's strategy is currency momentum, which can be tested with G10 daily FX pairs. The political risk measure is not available from free price data, so I implement the plain cross-sectional momentum leg from the abstract.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns over the last 63 weekdays up to the decision date. Flip the sign for USD_XXX pairs. Weights on pairs: XXX_USD get +w for long foreign currency; USD_XXX get -w. Skip the rebalance if any pair has missing data in the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-politicalrisk-filippou-2014 --match yes` (or `--match no --note "..."`)
