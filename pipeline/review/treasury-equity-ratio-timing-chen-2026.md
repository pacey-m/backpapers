# Treasury Debt to Equity Value Ratio Market Timing (`treasury-equity-ratio-timing-chen-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Treasury Debt, Equity Value, and Expected Returns (Yunlong Chen, Difang Huang, 2026). https://doi.org/10.2139/ssrn.7696704
- Found by: ssrn (`doi:10.2139/ssrn.7696704`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core predictor is the ratio of Treasury bond and note principal outstanding to equity market value. That needs Treasury debt statistics and aggregate market capitalisation, which no Yahoo daily price series carries, and no price-only proxy would be faithful.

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
      `python -m pipeline review treasury-equity-ratio-timing-chen-2026 --match yes` (or `--match no --note "..."`)
