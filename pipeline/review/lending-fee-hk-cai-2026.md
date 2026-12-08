# Securities Lending Fee Long-Short in Hong Kong Stocks (`lending-fee-hk-cai-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Pricing the Short Seller's Signal in Hong Kong: Securities Lending Fees and the Cross-section of Stock Returns (Xukai Cai, 2026). https://doi.org/10.2139/ssrn.7710700
- Found by: ssrn (`doi:10.2139/ssrn.7710700`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The core signal is the average securities-lending loan fee for Hong Kong stocks, which no free daily price series provides even approximately; the market (HKEX single stocks) is also not in the engine's universe.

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
      `python -m pipeline review lending-fee-hk-cai-2026 --match yes` (or `--match no --note "..."`)
