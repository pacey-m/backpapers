# Value and Momentum Everywhere (commodity and currency futures) (`value-momentum-everywhere-asness-2013`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021`); text used: full text (https://research-api.cbs.dk/ws/files/44523827/lasse_heje_pedersen_value_and_momentum_postprint.pdf), read in memory, references and proofs removed (11,840 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's value and momentum combination can be built from futures prices for its commodity and currency markets. The five-year value lookback has to be shortened, and its country-equity and government-bond groups cannot be formed from the available futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.2, annual return: 0.054, annual vol: 0.045
- Where: Table I, Panel B, row block 'Global other asset classes', 50-50 combination, rank-weighted Factor column (also Figure 2). Gross of costs, 1972-2011. It covers country indices, currencies, bonds and commodities with five-year value, so it is broader than our commodity and currency version.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Data, Commodity Futures); our own choice: The subset of contracts available to us; the dollar is treated as a zero-return member.
- Rule 2: found in the paper (Section I.B, Value and Momentum Measures)
- Rule 3: found in the paper (Internet Appendix, Table A4 caption); our own choice: 32 months instead of 60, forced by the engine's history window.
- Rule 4: found in the paper (Section I.D, equation (1)); our own choice: Minimum of 3 eligible markets per group and the eligibility requirement.
- Rule 5: found in the paper (Section I.D, equation (3))
- Rule 6: found in the paper (Section II.A, Return Premia)
- Rule 7: found in the paper (Section V, Volatility scaling); our own choice: 32-month window instead of three years; missing returns count as zero.
- Rule 8: found in the paper (Section V, Transaction costs)

## Notes from extraction to coding
Month-end closes are the last available close in each calendar month. P(t-32) is the month-end close 32 months before the current one, so 33 month-end points are needed. If the window supplied holds slightly fewer sessions than required for P(t-32), use the oldest month-end that is at least 31 months back, the same for every market. Add the dollar as a synthetic column with price 1.0 before ranking and remove it from the returned weights. Do not renormalise after removing it. The volatility estimate uses the combination weights (including the dollar's zero return) applied to daily simple returns as constant weights. If one group has no positions or zero volatility, give the other group weight 1. Return weight 0 for ineligible markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-momentum-everywhere-asness-2013 --match yes` (or `--match no --note "..."`)
