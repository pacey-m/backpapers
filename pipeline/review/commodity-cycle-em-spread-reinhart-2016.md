# Commodity Super-Cycle Regime: Emerging vs US Equity Spread (`commodity-cycle-em-spread-reinhart-2016`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Global Cycles: Capital Flows, Commodities, and Sovereign Defaults, 1815-2015 (Carmen Reinhart, Vincent Raymond Reinhart, Christoph Trebesch, 2016). https://doi.org/10.2139/ssrn.2744551
- Found by: openalex (`doi:10.2139/ssrn.2744551`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract only documents historical links between commodity cycles, capital flows and defaults, but it implies a tradable commodity-cycle regime rule: be short emerging markets in a commodity bust and long in a boom. I implemented that as a low-confidence ETF proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes, taking the last session of each month. Never trade DBC. If there is not enough history, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-cycle-em-spread-reinhart-2016 --match yes` (or `--match no --note "..."`)
