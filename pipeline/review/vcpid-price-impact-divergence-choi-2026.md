# Volume-Conditioned Price-Impact Divergence in Nasdaq-100 Futures (`vcpid-price-impact-divergence-choi-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Volume-Conditioned Price-Impact Divergence: A Microstructure Framework for Short-Horizon Return Predictability in Nasdaq-100 Futures (Myunghyun Choi, 2026). https://doi.org/10.2139/ssrn.7717883
- Found by: ssrn (`doi:10.2139/ssrn.7717883`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal needs order flow imbalance from order-book data on MNQ/NQ, which free daily or 1-minute price data cannot supply. The paper's own proxy pilot found no incremental information.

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
      `python -m pipeline review vcpid-price-impact-divergence-choi-2026 --match yes` (or `--match no --note "..."`)
