# Information Friction Graph Policy under T+1 Trading Constraints (`info-friction-graph-t1-policy-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Information Friction Graph State Evolution and High-Frequency Risk Premium Policy Simulation Under T+1 Market Constraints (Wendi Zhang, Muyang Cui, 2026). https://doi.org/10.21203/rs.3.rs-10927832/v1
- Found by: openalex (`doi:10.21203/rs.3.rs-10927832/v1`); text used: full text (https://www.researchsquare.com/article/rs-10927832/v1.pdf?c=1797594366000), read in memory, references and proofs removed (7,087 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's order-level policy depends on Level-2 order books, trade-by-trade orders and transactions, timestamped Chinese corporate and news texts and inventory records, none of which our data holds. It also leaves the trained policy and graph parameters unspecified.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review info-friction-graph-t1-policy-zhang-2026 --match yes` (or `--match no --note "..."`)
