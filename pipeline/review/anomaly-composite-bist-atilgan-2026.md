# All-Anomaly Composite Long-Short in Borsa Istanbul (`anomaly-composite-bist-atilgan-2026`)

- Outcome: **not_replicable** on 2026-12-15 (AI-generated, unverified)
- Paper: Which Anomalies Survive in Borsa Istanbul? Replication, Multiple Testing and Statistical Power in an Emerging Market (Yigit Atilgan, K. Ozgur Demirtas, A. Doruk Gunaydin, 2026). https://doi.org/10.2139/ssrn.7783899
- Found by: ssrn (`doi:10.2139/ssrn.7783899`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core strategy is an all-anomaly composite built from 153 stock anomalies in Borsa Istanbul. Most of them need accounting, liquidity or earnings-news data, and the engine has no survivorship-free Turkish stock universe. Only the abstract is available, and it gives no tradable rule that daily prices alone could implement.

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
      `python -m pipeline review anomaly-composite-bist-atilgan-2026 --match yes` (or `--match no --note "..."`)
