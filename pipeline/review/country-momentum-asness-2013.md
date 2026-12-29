# Value and Momentum Everywhere: Country Equity Index Momentum (`country-momentum-asness-2013`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021#country-equity-index-value-and-momentum`); text used: full text (https://research-api.cbs.dk/ws/files/44523827/lasse_heje_pedersen_value_and_momentum_postprint.pdf), read in memory, references and proofs removed (11,840 characters)
- One of several strategies in this paper: Country Equity Index Value and Momentum: Monthly rank-weighted long-short portfolios across developed-market country ETFs (such as SPY, EWA, EWC, EWG, EWJ, EWU, EWL), half on 12-month momentum skipping the last month and half on long-term reversal as a price-based value proxy for the paper's book-to-market measure.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's country-index momentum factor is an authors' own long-short rule that country ETFs can test. The value half is left out: it uses book-to-market, and the authors' five-year-return alternative needs more history than the engine supplies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.63, annual return: 0.074, annual vol: 0.118
- Where: Table I, Panel B, country indices (01/1978-07/2011), momentum 'Factor' (rank-weighted long-short) column; gross of costs, on index futures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Global Equity Indices); our own choice: Country ETFs as proxies; Portugal omitted.
- Rule 2: found in the paper (Section I.B, Value and Momentum Measures)
- Rule 3: found in the paper (Section I.A, Global Equity Indices); our own choice: Holding no positions below eight eligible markets, and the eligibility test on the two month-end closes.
- Rule 4: found in the paper (Section I.D, Value and Momentum Factors, equation (1)); our own choice: Average rank for ties.
- Rule 5: found in the paper (Section I.D, Value and Momentum Factors)
- Rule 6: found in the paper (Section V, Transaction costs)

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month in the history. On a rebalance date, the current month is t, so the signal uses the month-end closes 1 and 12 months before the current one (13 month-end observations including the current one). Do not use the current month's close in the signal. To respect the gross exposure limit of 2 despite floating-point rounding, a tiny shrink factor such as 0.999999 is acceptable.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-momentum-asness-2013 --match yes` (or `--match no --note "..."`)
