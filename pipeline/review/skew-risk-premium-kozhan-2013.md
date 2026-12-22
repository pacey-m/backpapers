# S&P 500 Skew Risk Premium via Skew Swaps (`skew-risk-premium-kozhan-2013`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: The Skew Risk Premium in the Equity Index Market (Roman Kozhan, Anthony John Neuberger, Paul Georg Schneider, 2013). https://doi.org/10.1093/rfs/hht039
- Found by: openalex (`doi:10.1093/rfs/hht039`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy swaps option-implied third moments for realized ones, using replicating portfolios of S&P 500 index options at many strikes. No free daily price series can supply this option-chain data, even approximately.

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
      `python -m pipeline review skew-risk-premium-kozhan-2013 --match yes` (or `--match no --note "..."`)
