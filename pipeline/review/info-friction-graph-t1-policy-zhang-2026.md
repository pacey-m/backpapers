# Information Friction Graph State Evolution under T+1 Constraints (`info-friction-graph-t1-policy-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Information Friction Graph State Evolution and High-Frequency Risk Premium Policy Simulation Under T+1 Market Constraints (Wendi Zhang, Muyang Cui, 2026). https://doi.org/10.21203/rs.3.rs-10927832/v1
- Found by: openalex (`doi:10.21203/rs.3.rs-10927832/v1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The framework's core signal comes from high-frequency order books, trade records and event-text semantics fed into a graph model. No free daily price series can approximate those inputs, and the abstract gives no price-only trading rule to fall back on.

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
      `python -m pipeline review info-friction-graph-t1-policy-zhang-2026 --match yes` (or `--match no --note "..."`)
