# Multi-Asset Trend Following as an Inflation Hedge (`inflation-trend-multiasset-neville-2021`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Best Strategies for Inflationary Times (Henry Neville, Teun Draaisma, Ben Funnell, Campbell R. Harvey, Otto Van Hemert, 2021). https://doi.org/10.3905/jpm.2021.1.274
- Found by: openalex (`doi:10.3905/jpm.2021.1.274`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names multi-asset trend-following as the most reliable inflation hedge among active strategies, and it can be tested on futures with daily prices. Only the abstract is available, so the details are standard assumptions and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip a market with fewer than 253 sessions of history on a given date (weight 0). Sign of exactly 0 counts as -1. Futures are the engine's front contracts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review inflation-trend-multiasset-neville-2021 --match yes` (or `--match no --note "..."`)
