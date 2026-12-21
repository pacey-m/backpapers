# Lunar Waxing-Half Rule on E-mini S&P 500 Futures (`lunar-waxing-es-futures-lee-2014`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Do lunar phases affect US REIT returns? (M-T Lee, M-L Lee, B-H Chiu, C-L Lee, 2014). https://doi.org/10.1080/10293523.2014.11082570
- Found by: openalex (`doi:10.1080/10293523.2014.11082570#lunar-phase-on-equity-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Lunar phase on equity index futures: Same waxing-half long, waning-half flat rule on ES=F (E-mini S&P 500) futures, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The lunar phase is a deterministic calendar signal computable from the date alone, so the main paper's waxing-half rule can be applied to E-mini S&P 500 futures as a distinct instrument test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Phase uses the date alone (no external data). Use the same ES=F return series for P&L; weight is either 1.0 or 0.0. Compute elapsed days as (date at 12:00 UTC - 2000-01-06 18:14 UTC) in days, then mod by 29.530588853.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lunar-waxing-es-futures-lee-2014 --match yes` (or `--match no --note "..."`)
