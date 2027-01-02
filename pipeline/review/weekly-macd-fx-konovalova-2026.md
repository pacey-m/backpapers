# Weekly MACD Signal-Line Crossover on Major Currency Pairs (`weekly-macd-fx-konovalova-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: EVALUATING THE EFFECTIVENESS OF SPECULATIVE STRATEGIES USED BY RETAIL INVESTORS IN THE FOREX MARKET (М.Е. Коновалова, О.Ю. Кузьмина, Н. Н. Лоторева, М. С. Кшнякина, Е.В. Слесаренко, 2026). https://doi.org/10.26730/2587-5574-2026-4-66-75
- Found by: openalex (`doi:10.26730/2587-5574-2026-4-66-75#weekly-macd-crossover-on-major-currency-pairs`); text used: full text (https://cyberleninka.ru/article/n/otsenka-effektivnosti-spekulyativnyh-strategiy-chastnyh-investorov-na-rynke-foreks/pdf), read in memory, references and proofs removed (2,908 characters)
- One of several strategies in this paper: Weekly MACD Crossover on Major Currency Pairs: On weekly closes of EUR_USD, GBP_USD, USD_JPY, USD_CAD, AUD_USD, USD_CHF and NZD_USD, go long when the MACD line is above its signal line and short when it is below (standard 12/26/9 settings, which the paper does not state), with equal weights and weekly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper backtests a MACD strategy on weekly bars of seven major dollar pairs, which daily currency rates can reproduce. Its signal-line rule and weekly horizon differ from the EMA-crossover entries already in the library, but the MACD settings and entry rule are not stated, so this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Results, p. 71); our own choice: Trading at the next session's close; the pairs are those in the paper's Table 6 without gold.
- Rule 2: found in the paper (Section 2, Materials and Methods, p. 68); our own choice: Building weekly bars from daily closes and using all available history.
- Rule 3: found in the paper (Section 3, p. 71); our own choice: The 12 and 26 periods and the starting value of the averages are not stated for MACD.
- Rule 4: our own choice: The whole rule: 9-period simple-average signal line.
- Rule 5: our own choice: The whole rule: crossover direction, always in the market, minimum history.
- Rule 6: our own choice: The whole rule: equal one-seventh weights and no stops, take-profits or filters.

## Notes from extraction to coding
Build weekly closes by grouping each pair's non-missing daily closes by calendar week (ISO year and week) and taking the last one; the week of the decision date is included, since the decision is made on its last session. Compute the averages with pandas ewm(span=12, adjust=False) and ewm(span=26, adjust=False), and the signal line as rolling(9).mean() of the MACD line. Require at least 35 weekly closes per pair. Return a target weight for all seven pairs on every weekly call (+1/7, -1/7 or 0). Treat differences within floating-point noise (for example below 1e-12 times the price) as equal. The state depends only on which line is higher, so no memory of past crossovers is needed and the first decision takes the current state.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekly-macd-fx-konovalova-2026 --match yes` (or `--match no --note "..."`)
