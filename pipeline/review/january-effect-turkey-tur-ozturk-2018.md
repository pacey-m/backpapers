# January Effect on Turkish Equities (TUR ETF) (`january-effect-turkey-tur-ozturk-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: THE IMPACT OF CALENDAR ANOMALIES ON STOCK RETURN AND VOLATILITY: EVIDENCE FROM TURKISH STOCK MARKET (Mutlu Başaran Öztürk, Mustafa Uysal, Halil ARSLAN, Temur Kayhan, 2018). https://doi.org/10.25287/ohuiibf.381031
- Found by: openalex (`doi:10.25287/ohuiibf.381031`); text used: open-access PDF (https://dergipark.org.tr/en/download/article-file/423335), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper tests calendar dummies (weekday, January, Ramadan) on Turkish equity indices and finds no effects. The January effect can still be traded as a simple calendar rule on the iShares MSCI Turkey ETF (TUR), using free daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 if the decision month-end is December, 0.0 for every other month-end. Only rebalance at month-end sessions. Since the January exit is decided on the last January session, the position covers January only (with execution lag).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-turkey-tur-ozturk-2018 --match yes` (or `--match no --note "..."`)
