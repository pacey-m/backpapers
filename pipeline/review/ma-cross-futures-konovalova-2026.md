# EMA 12/26 Crossover on Non-Currency Futures (`ma-cross-futures-konovalova-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: EVALUATING THE EFFECTIVENESS OF SPECULATIVE STRATEGIES USED BY RETAIL INVESTORS IN THE FOREX MARKET (М.Е. Коновалова, О.Ю. Кузьмина, Н. Н. Лоторева, М. С. Кшнякина, Е.В. Слесаренко, 2026). https://doi.org/10.26730/2587-5574-2026-4-66-75
- Found by: openalex (`doi:10.26730/2587-5574-2026-4-66-75#moving-average-crossover-on-non-currency-futures`); text used: full text (https://cyberleninka.ru/article/n/otsenka-effektivnosti-spekulyativnyh-strategiy-chastnyh-investorov-na-rynke-foreks/pdf), read in memory, references and proofs removed (2,908 characters)
- One of several strategies in this paper: Moving-average crossover on non-currency futures: Apply the 20/50-day moving-average crossover, long or short and checked daily, to ES=F, ZN=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F and LE=F with equal notional weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's moving-average strategy is a 12/26 exponential crossover that needs only daily closes, and applying it unchanged to non-currency futures counts as the authors' rule. The 20/50 periods in the earlier abstract-only description are not in the paper, so the authors' 12/26 is used.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 69); our own choice: The nine non-currency futures; the paper tests currency pairs and gold
- Rule 2: found in the paper (Section 3, p. 69); our own choice: Smoothing factor and starting value; the 12/26 periods are stated on p. 72
- Rule 3: found in the paper (Section 3, Observation 2, p. 72); our own choice: Long/short reversal, flat when equal or short of history, no stop-loss or profit target
- Rule 4: found in the paper (Section 3, p. 69); our own choice: Holding until the opposite crossover
- Rule 5: our own choice: Equal notional weights of 1/9, reset daily

## Notes from extraction to coding
Use pandas ewm(span=12, adjust=False) and ewm(span=26, adjust=False) on each column after dropping its NaNs. A market with fewer than 26 valid closes gets weight 0. Keep the 1/9 weight per market even when some are flat; do not redistribute it. Return the full target weight vector on every daily call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-cross-futures-konovalova-2026 --match yes` (or `--match no --note "..."`)
