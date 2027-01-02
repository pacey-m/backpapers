# EMA 12/26 Crossover on Major Currencies and Gold (`ema-crossover-forex-gold-konovalova-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: EVALUATING THE EFFECTIVENESS OF SPECULATIVE STRATEGIES USED BY RETAIL INVESTORS IN THE FOREX MARKET (М.Е. Коновалова, О.Ю. Кузьмина, Н. Н. Лоторева, М. С. Кшнякина, Е.В. Слесаренко, 2026). https://doi.org/10.26730/2587-5574-2026-4-66-75
- Found by: openalex (`doi:10.26730/2587-5574-2026-4-66-75`); text used: full text (https://cyberleninka.ru/article/n/otsenka-effektivnosti-spekulyativnyh-strategiy-chastnyh-investorov-na-rynke-foreks/pdf), read in memory, references and proofs removed (2,908 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper backtests an exponential moving-average strategy (12/26) on seven major currency pairs and gold, and CME daily futures cover all eight markets. The earlier entry's 20/50 averages and currency-only universe do not match the full text.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 69); our own choice: Using CME futures in place of spot pairs and spot gold.
- Rule 2: found in the paper (Section 3, Observation 2, p. 72 (EMA choice on p. 69; daily results in Table 2)); our own choice: Recursive EMA seeding over all history; the 78-close minimum; inverting the futures price for three pairs.
- Rule 3: NOT found in the paper
- Rule 4: our own choice: Equal 1/8 notional weight per market; the paper gives no position size or allocation.
- Rule 5: our own choice: Daily check, next-close fills, resetting weights only on signal changes, no stops or filters.

## Notes from extraction to coding
Use pandas ewm(span=12, adjust=False).mean() and ewm(span=26, adjust=False).mean() on each market's non-missing closes. For 6J=F, 6C=F and 6S=F apply them to 1/close, then multiply the resulting direction by -1 to get the futures weight. A market with fewer than 78 valid closes has weight 0. A market with no price on the decision date keeps its last computed signal. To decide between new targets and 'no change', compare today's vector of signs with the one computed on data up to the previous session. If nothing is held yet (first decision), send the targets for the current state without waiting for a fresh cross.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ema-crossover-forex-gold-konovalova-2026 --match yes` (or `--match no --note "..."`)
