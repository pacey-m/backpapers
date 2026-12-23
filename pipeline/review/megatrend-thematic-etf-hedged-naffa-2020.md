# ESG Megatrend Thematic ETFs Hedged Against Global Equities (`megatrend-thematic-etf-hedged-naffa-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Performance measurement of ESG-themed megatrend investments in global equity markets using pure factor portfolios methodology (Helena Naffa, Máté Fain, 2020). https://doi.org/10.1371/journal.pone.0244225
- Found by: openalex (`doi:10.1371/journal.pone.0244225`); text used: open-access PDF (https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0244225&type=printable), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's exact signal (stock-level megatrend exposure from ETF fund flows, with pure factor portfolios built from cross-sectional regressions on about 2,700 global stocks and 100+ factors) needs data we do not have. Its tradable claim, that ESG-themed megatrend baskets earn a small positive alpha against the global market, can be approximated with thematic ETFs hedged against ACWI, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights: +0.10 for each of ICLN, PHO, MOO, ROBO, CIBR and -0.50 for ACWI at each month-end. ROBO and CIBR started in 2013 and 2015, so the backtest should have enough warm-up. If an ETF has no price, give it weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review megatrend-thematic-etf-hedged-naffa-2020 --match yes` (or `--match no --note "..."`)
