# Quant Fund Flows and Anomaly Profitability Timing (`quant-flow-anomaly-timing-akbas-2016`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Capital Market Efficiency and Arbitrage Efficacy (Ferhat Akbas, Will J. Armstrong, Sorin M. Sorescu, Avanidhar Subrahmanyam, 2016). https://doi.org/10.1017/s0022109016000223
- Found by: openalex (`doi:10.1017/s0022109016000223`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is the capital flow into quant funds that trade anomalies, which comes from fund-level flow data. No free daily price series carries it, and the abstract gives no price-only rule that could stand in for it.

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
      `python -m pipeline review quant-flow-anomaly-timing-akbas-2016 --match yes` (or `--match no --note "..."`)
