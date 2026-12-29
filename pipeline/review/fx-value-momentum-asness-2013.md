# Value and Momentum Everywhere: G10 Currency Blend (`fx-value-momentum-asness-2013`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021#g10-currency-value-momentum-blend`); text used: full text (https://research-api.cbs.dk/ws/files/44523827/lasse_heje_pedersen_value_and_momentum_postprint.pdf), read in memory, references and proofs removed (11,840 characters)
- One of several strategies in this paper: G10 currency value-momentum blend: Monthly cross-sectional long-short on G10 currency pairs using a 50/50 blend of 12-month momentum and long-term reversal as the value proxy.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds a 50/50 value and momentum rank-weighted long-short factor on ten G10 currencies, which G10 pairs can test. The five-year value lookback exceeds the engine's history window and past interest rates are not readable, so both are approximated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.69, annual return: None, annual vol: None
- Where: Table I, Panel B, Currencies (01/1979-07/2011), 50-50 combination, rank-weighted Factor column: Sharpe 0.69, gross of costs, with five-year value. Figure 2 shows the same figure.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Currencies)
- Rule 2: found in the paper (Section I.A, Currencies); our own choice: Spot rates plus the current rate difference stand in for forward returns.
- Rule 3: found in the paper (Section I.B); our own choice: Interest approximated by the current rate difference times 11/12.
- Rule 4: found in the paper (Section I.B); our own choice: 30-month lookback instead of five years, and interest approximated by the current rate difference.
- Rule 5: found in the paper (Section I.D, equation (1)); our own choice: Average rank for ties.
- Rule 6: found in the paper (Section I.D, equation (3))
- Rule 7: found in the paper (Section I.A, Currencies); our own choice: Mapping of currency weights to market-convention pairs.
- Rule 8: found in the paper (Section V, Transaction costs)

## Notes from extraction to coding
Month-end price means the last session of each calendar month in the window. At a month-end decision, t is the current close, t-1 the previous month-end, and t-12 and t-30 count back in the same way (31 month-end points are needed). If history is insufficient, return zero weights. Check the sign and units of the engine's rate difference: it should be base minus quote, as a decimal fraction per year. Convert to currency minus USD before use. The dollar is included in both rankings with signal 0. Each factor's ten weights sum to zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-value-momentum-asness-2013 --match yes` (or `--match no --note "..."`)
