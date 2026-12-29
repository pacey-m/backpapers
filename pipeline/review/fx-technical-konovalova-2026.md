# Weekly MACD Crossover on Seven Major Currency Pairs (`fx-technical-konovalova-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: EVALUATING THE EFFECTIVENESS OF SPECULATIVE STRATEGIES USED BY RETAIL INVESTORS IN THE FOREX MARKET (М.Е. Коновалова, О.Ю. Кузьмина, Н. Н. Лоторева, М. С. Кшнякина, Е.В. Слесаренко, 2026). https://doi.org/10.26730/2587-5574-2026-4-66-75
- Found by: openalex (`doi:10.26730/2587-5574-2026-4-66-75#weekly-macd-crossover-on-major-currency-pairs`); text used: full text (https://cyberleninka.ru/article/n/otsenka-effektivnosti-spekulyativnyh-strategiy-chastnyh-investorov-na-rynke-foreks/pdf), read in memory, references and proofs removed (2,908 characters)
- One of several strategies in this paper: Weekly MACD Crossover on Major Currency Pairs: On weekly closes of EUR_USD, GBP_USD, USD_JPY, USD_CAD, AUD_USD, USD_CHF and NZD_USD, go long when the MACD line is above its signal line and short when it is below (standard 12/26/9 settings, which the paper does not state), with equal weights and weekly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper backtests a MACD strategy on seven major currency pairs, with a full table for the weekly timeframe, and it can be tested on daily currency rates. The exact settings and trade rule are not stated, so they are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 69); our own choice: Gold is left out because the MACD tables show no trades for it.
- Rule 2: found in the paper (Section 3, p. 71, before Table 6); our own choice: Choice of the weekly timeframe among those tested; weekly close taken as the last daily close of the week.
- Rule 3: found in the paper (Section 3, p. 72, Observation 2); our own choice: The 12/26 settings are mentioned for the moving-average test; applying them to MACD, the 9-period signal line and its simple average are our choice.
- Rule 4: our own choice: The whole rule: long above and short below the signal line, flat on equality, and no stops or filters.
- Rule 5: our own choice: Equal weights of 1/7 per pair, reset weekly.

## Notes from extraction to coding
Group daily closes by calendar week and take each week's last available value; the decision date is the last session of its week. Compute the EMAs recursively (pandas ewm with span=12 or 26, adjust=False) over all available weekly closes (about 140 weeks). The signal line is rolling(9).mean() of the MACD line. Require at least 35 weekly closes for a pair, otherwise give it weight 0. Weights stay 1/7 per pair even if some pair has no position. Handle each pair's missing values by dropping them before the calculation.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-technical-konovalova-2026 --match yes` (or `--match no --note "..."`)
