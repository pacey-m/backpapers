# Value and Momentum in Commodity Futures (`value-momentum-everywhere-asness-2013`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021`); text used: full text (https://research-api.cbs.dk/ws/files/44523827/lasse_heje_pedersen_value_and_momentum_postprint.pdf), read in memory, references and proofs removed (11,840 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's commodity-futures value and momentum factor can be built from daily futures prices and is not yet in the library. The one forced change is that the five-year value window must be shortened to fit the engine's price history.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.77, annual return: 0.171, annual vol: 0.222
- Where: Table I, Panel B, Commodities (01/1972-07/2011), 50/50 combination, signal rank-weighted 'Factor' column; gross of costs. The printed return and volatility are larger than a plain average of the two factor legs would suggest, so compare on the Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Commodity Futures); our own choice: Restricted to the 21 available markets.
- Rule 2: found in the paper (Section V, Transaction costs)
- Rule 3: found in the paper (Section I.B)
- Rule 4: found in the paper (Section I.B); our own choice: 32-month window instead of five years; futures returns instead of spot prices.
- Rule 5: found in the paper (Section I.D, equation (1)); our own choice: Average rank for ties.
- Rule 6: found in the paper (Section I.D)
- Rule 7: found in the paper (Section I.D, equation (3))

## Notes from extraction to coding
Build month-end prices from the daily history, taking the last available close in each calendar month. The decision date is the last session of the current month, so it is month-end m. Momentum = P[m-1]/P[m-12] - 1. Value = P[m-32]/P[m]. A market enters a factor only if all the prices that factor needs are present (not NaN). If the history window does not yet reach m-32 for any market (the data start limits the first decisions), use the oldest available month-end that is at least 24 months back for the value signal; with less than that, value weights are zero. If a factor has fewer than 4 eligible markets, set that factor to zero. Do not rescale the combined weights after netting the two factors. Use only price ratios, never price levels. If a back-adjusted price is zero or negative, treat that market's signal as missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-momentum-everywhere-asness-2013 --match yes` (or `--match no --note "..."`)
