# Factor Timing with ETF Spread Valuation Proxy (`factor-spread-timing-proxy-haddad-2020`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Factor Timing (Valentin Haddad, Serhiy Kozak, Shrihari Santosh, 2020). https://doi.org/10.1093/rfs/hhaa017
- Found by: openalex (`doi:10.1093/rfs/hhaa017`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The idea of timing market-neutral equity factors can be approximated with factor-ETF long-short spreads, timed by a price-based valuation proxy because book-to-market data is not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use a log-price ratio over the last 500 sessions inclusive of the decision date. If std is 0 or NaN, set the signal to 0. Weights come from the month-end close and are executed by the engine at the next close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-spread-timing-proxy-haddad-2020 --match yes` (or `--match no --note "..."`)
