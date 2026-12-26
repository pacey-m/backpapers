# Net Stock Issuance Long-Short in Korean Equities (`stock-issuance-eom-2013`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Tactical Asset Allocation and Stock Issuance in the Korean Stock Market (Chanyoung Eom, Hyoung‐Goo Kang, Soo Hyun Kim, 2013). https://doi.org/10.2753/ree1540-496x4905s407
- Found by: openalex (`doi:10.2753/ree1540-496x4905s407`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sorts individual Korean stocks by how many shares they issued, which needs firm-level shares-outstanding data that free daily prices do not contain. There is also no free point-in-time Korean stock universe in the engine.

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
      `python -m pipeline review stock-issuance-eom-2013 --match yes` (or `--match no --note "..."`)
