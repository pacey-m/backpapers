# Momentum Among Expensive Futures Markets (`expensive-momentum-futures-asness-1997`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Interaction of Value and Momentum Strategies (Clifford S. Asness, 1997). https://doi.org/10.2469/faj.v53.n2.2069
- Found by: openalex (`doi:10.2469/faj.v53.n2.2069#momentum-among-expensive-futures-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Momentum among expensive futures markets: Across equity-index, Treasury, energy, metal, grain, livestock and currency futures, take the markets with above-median return from about two years to one year ago (expensive). Within them, go long the top and short the bottom 12-month momentum (skipping the latest month), rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's finding that momentum is strongest among expensive assets can be tested on a cross-asset futures universe using only daily prices, with past return standing in for valuation. It is a long-short momentum spread restricted to the expensive half of the markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close in each calendar month of the history, with the decision date as P(0). Drop missing values per market (forward-fill only gaps within the series) and do not fill before a market's first price. Daily returns are simple percentage changes. If a price used in a ratio is zero or negative, or a score is not finite, treat that market as ineligible for that month. Break ranking ties by the order of the instruments list. With all 35 markets eligible, the expensive group has 17 and each leg has 5. Return zero weights for every market not selected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review expensive-momentum-futures-asness-1997 --match yes` (or `--match no --note "..."`)
