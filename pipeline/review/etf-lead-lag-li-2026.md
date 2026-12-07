# Minute-Level Lead-Lag Trading in Matched ETF Pairs (QQQ/QQQM) (`etf-lead-lag-li-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Same Exposure, Different Clocks: Price Discovery And Cost-Aware Trading In Matched ETFs (Silu Li, John M. Mulvey, Siyu Li, 2026). https://doi.org/10.2139/ssrn.7703138
- Found by: ssrn (`doi:10.2139/ssrn.7703138`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy trades a one-minute lead-lag between matched ETFs, with LSTM forecasts and NBBO quotes. The engine can only decide at a few fixed times of day and fills one minute later, by which point the follower has already closed most of the gap. Its 5 bps cost would also be far above the 1-2 bps at which the paper's edge is already marginal.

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
      `python -m pipeline review etf-lead-lag-li-2026 --match yes` (or `--match no --note "..."`)
