# Value Spread Timing of Country Equity Strategies (`value-spread-strategy-timing-zaremba-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Strategies can be expensive too! The value spread and asset allocation in global equity markets (Adam Zaremba, Mehmet Umutlu, 2018). https://doi.org/10.1080/00036846.2018.1489523
- Found by: openalex (`doi:10.1080/00036846.2018.1489523`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core idea (rank country long-short equity strategies by their value spread, then go long the widest and short the narrowest) cannot use the book-to-market data it relies on. A price-only proxy for the value measure on country ETFs lets us test the idea, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last trading day of each month as the month-end price. Month index t is the current month-end; t-1 is the prior month-end. Skip the decision until at least 31 month-ends exist and all 18 ETFs have prices; drop a country if it lacks data. With fewer than 18 valid countries use thirds rounded down (n//3). Weights per leg are 1/(2*leg size) so each strategy contributes gross 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-spread-strategy-timing-zaremba-2018 --match yes` (or `--match no --note "..."`)
