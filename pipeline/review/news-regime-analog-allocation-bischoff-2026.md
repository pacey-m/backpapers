# News-Based Growth-Inflation Regime Analog Allocation (`news-regime-analog-allocation-bischoff-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: A News-Based Approach to Macro Regime Identification and Asset Allocation (Marco Bischoff, Alexander Eisele, Matthias Uhl, 2026). https://doi.org/10.3905/jpm.2026.104
- Found by: openalex (`doi:10.3905/jpm.2026.104`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is machine-classified news sentiment from a structured news analytics feed, which no free daily price series can supply even approximately. The paper's conventional-indicator benchmark also relies on macro releases that Yahoo prices do not carry.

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
      `python -m pipeline review news-regime-analog-allocation-bischoff-2026 --match yes` (or `--match no --note "..."`)
