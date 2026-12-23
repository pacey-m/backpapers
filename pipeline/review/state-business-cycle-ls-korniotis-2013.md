# State-Level Business Cycle Geography Long-Short (`state-business-cycle-ls-korniotis-2013`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: State‐Level Business Cycles and Local Return Predictability (George M. Korniotis, Alok Kumar, 2013). https://doi.org/10.1111/jofi.12017
- Found by: openalex (`doi:10.1111/jofi.12017`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signals are state-level unemployment rates and housing collateral ratios, applied to portfolios of stocks grouped by headquarters state. Neither the macro series nor the firm-to-state mapping can be obtained from free daily Yahoo prices, and the S&P 500 universe carries no location data.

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
      `python -m pipeline review state-business-cycle-ls-korniotis-2013 --match yes` (or `--match no --note "..."`)
