# Value and Momentum Everywhere (commodity and currency futures) (`value-momentum-everywhere-asness-2013`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021`); text used: full text (https://research-api.cbs.dk/ws/files/44523827/lasse_heje_pedersen_value_and_momentum_postprint.pdf), read in memory, references and proofs removed (11,840 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors' value and momentum measures for non-stock assets need only prices, so their rank-weighted 50/50 strategy can be built on commodity and currency futures. The 5-year value window must be shortened, and the country index, government bond and individual stock legs cannot be part of a futures universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.2, annual return: 0.054, annual vol: 0.045
- Where: Table I, Panel B, 'Global other asset classes' row, 50-50 combination, signal-weighted Factor column, 1972-2011, gross of costs. It also includes country index and government bond groups, which our version omits, and uses 5-year value.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Data (commodity futures and currencies)); our own choice: The subset of markets available as futures; the currency list follows the paper's ten minus Norway and Sweden.
- Rule 2: found in the paper (Section V, Transaction costs)
- Rule 3: found in the paper (Section I.B, Value and Momentum Measures)
- Rule 4: found in the paper (Section I.B, value for non-stock assets); our own choice: A 32-month window instead of five years.
- Rule 5: found in the paper (Section I.D, Value and Momentum Factors); our own choice: Eligibility of a market depends on having the required price history.
- Rule 6: found in the paper (Section II.A, Return Premia); our own choice: Trailing 672-session volatility of current weights instead of full-sample volatility.
- Rule 7: found in the paper (Table I caption)

## Notes from extraction to coding
Take month-end prices as the last available price of each calendar month in the history window. t is the decision month-end, so value needs 33 month-end observations and momentum needs 13 (it uses t-12 and t-1). A future missing the needed month-end price is left out of that signal's ranking only. Rank value and momentum separately, and compute the group volatilities separately for each. For volatility, use simple daily returns of the back-adjusted series, treat missing returns as 0, and include the US dollar as a zero-return column. Use however many returns are available if fewer than 672, with at least 250. If a group has fewer than 3 eligible members or zero volatility for a signal, drop it for that signal and renormalise the group weights. If all signals in a group are tied, its weights are zero. The gross exposure of the result cannot exceed 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-momentum-everywhere-asness-2013 --match yes` (or `--match no --note "..."`)
