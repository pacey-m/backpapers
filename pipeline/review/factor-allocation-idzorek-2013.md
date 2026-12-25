# Mean-Variance Allocation Across Long-Short Risk Factors (`factor-allocation-idzorek-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Factor-Based Asset Allocation vs. Asset-Class-Based Asset Allocation (Thomas M. Idzorek, Maciej Kowara, 2013). https://doi.org/10.2469/faj.v69.n3.7
- Found by: openalex (`doi:10.2469/faj.v69.n3.7`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper compares optimised allocations over risk factors with allocations over asset classes, and the factor-based side can be built from ETF spreads with daily prices. Only the abstract is available, so the factor set and optimiser settings are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Factor order: market, size, value, term, credit, mortgage. Use np.linalg.solve on C (fall back to no positions if it is singular). Drop no rows other than those with a missing price in any of the ten ETFs, and require 504 complete returns. Apply the volatility scaling before netting, and the gross cap after netting.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-allocation-idzorek-2013 --match yes` (or `--match no --note "..."`)
