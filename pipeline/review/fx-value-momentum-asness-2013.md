# Value and Momentum Everywhere: G10 Currency Value-Momentum Combination (`fx-value-momentum-asness-2013`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021#g10-currency-value-momentum-blend`); text used: full text (https://research-api.cbs.dk/ws/files/44523827/lasse_heje_pedersen_value_and_momentum_postprint.pdf), read in memory, references and proofs removed (11,840 characters)
- One of several strategies in this paper: G10 currency value-momentum blend: Monthly cross-sectional long-short on G10 currency pairs using a 50/50 blend of 12-month momentum and long-term reversal as the value proxy.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and reports this portfolio itself (Table I, Panel B, currencies): a 50/50 mix of rank-weighted value and momentum factors on ten developed-market currencies. Both signals can be built from daily spot rates and interest differentials, on the same currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.69, annual return: 0.056, annual vol: 0.08
- Where: Table I, Panel B, Currencies (01/1979-07/2011), 50-50 Combination, Factor column, gross of costs. The printed return and volatility are larger than a plain 50/50 average of the two factor columns would give, so compare the Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Currencies)
- Rule 2: found in the paper (Section I.A, Currencies); our own choice: Daily accrual of the rate differential over 260 weekdays, in place of forward returns.
- Rule 3: found in the paper (Section I.B)
- Rule 4: found in the paper (Section I.B)
- Rule 5: found in the paper (Section I.D, equation (1)); our own choice: Average ranks for ties.
- Rule 6: found in the paper (Section I.D)
- Rule 7: found in the paper (Section I.D, equation (3))
- Rule 8: found in the paper (Section V, Transaction costs); our own choice: The exact rebalance day (last weekday of the month).

## Notes from extraction to coding
Check the sign convention of the engine's rate difference: it is assumed to be base minus quote. For CCY_USD pairs the daily currency return is S_t/S_{t-1} - 1 + diff/260. For USD_CCY pairs it is S_{t-1}/S_t - 1 - diff/260. Compound the daily returns into the index and sample it at month-ends. The value signal needs 61 month-ends of history (about 1,330 weekday sessions), so request enough history for the backtest to start in 2018. Include USD in both rankings with signal exactly 0. If a currency lacks the required history, leave it out of that month's ranking, use the mean rank of those present and rescale each side to 1. Do not rescale the combined weights after the 50/50 average: offsetting value and momentum positions are meant to reduce gross exposure.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-value-momentum-asness-2013 --match yes` (or `--match no --note "..."`)
