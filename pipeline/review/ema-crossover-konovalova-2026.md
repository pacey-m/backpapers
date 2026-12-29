# EMA 12/26 Crossover on Major Currencies and Gold (`ema-crossover-konovalova-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: EVALUATING THE EFFECTIVENESS OF SPECULATIVE STRATEGIES USED BY RETAIL INVESTORS IN THE FOREX MARKET (М.Е. Коновалова, О.Ю. Кузьмина, Н. Н. Лоторева, М. С. Кшнякина, Е.В. Слесаренко, 2026). https://doi.org/10.26730/2587-5574-2026-4-66-75
- Found by: openalex (`doi:10.26730/2587-5574-2026-4-66-75`); text used: full text (https://cyberleninka.ru/article/n/otsenka-effektivnosti-spekulyativnyh-strategiy-chastnyh-investorov-na-rynke-foreks/pdf), read in memory, references and proofs removed (2,908 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's first strategy is a 12/26 exponential moving-average crossover on seven dollar currency pairs and gold. All eight markets have CME futures with daily prices, so it can be tested on daily closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 69); our own choice: Use of CME futures in place of spot pairs
- Rule 2: found in the paper (Section 3, Observation 2, p. 72 (periods 12/26; EMA choice on p. 69)); our own choice: Initialisation of the exponential averages
- Rule 3: found in the paper (Section 3, p. 69, Table 2); our own choice: Choice of the daily timeframe among those tested; execution at the next close
- Rule 4: found in the paper (Section 4, Conclusions (opening of the discussion of the two indicator strategies), p. 71); our own choice: The paper names a moving-average strategy but does not state its mechanics: long above and short below, reversal at each cross, and no stops or filters are our choice
- Rule 5: our own choice: Equal notional weight of 1/8 per market with no volatility scaling

## Notes from extraction to coding
Use pandas ewm(span=N, adjust=False).mean() on each column's non-missing closes within the history window, for N=12 and N=26. Require at least 100 closes for a market before taking a position in it (our choice, for EMA warm-up); otherwise its weight is 0. If the two averages are exactly equal, use weight 0. On each day, every market's weight is sign(EMA12 - EMA26) / 8. Markets without a signal stay at 0, and their share is not redistributed. Do not flip the sign for 6J, 6C or 6S: the signal and the position are both on the futures price. Only the sign of the EMA difference is used, never the price level.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ema-crossover-konovalova-2026 --match yes` (or `--match no --note "..."`)
