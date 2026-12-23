# Aggregate Implied Volatility Spread Market Timing (`aggregate-ivspread-timing-han-2021`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Information Content of Aggregate Implied Volatility Spread (Bing Han, Gang Li, 2021). https://doi.org/10.1287/mnsc.2019.3520
- Found by: openalex (`doi:10.1287/mnsc.2019.3520`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal, the cross-sectional average of at-the-money call minus put implied volatilities across individual equity options, needs option-level implied volatility data. No free daily price series provides it, even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review aggregate-ivspread-timing-han-2021 --match yes` (or `--match no --note "..."`)
