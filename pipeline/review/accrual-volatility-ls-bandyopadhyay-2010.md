# Accrual Volatility Decile Long-Short (`accrual-volatility-ls-bandyopadhyay-2010`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: The Accrual Volatility Anomaly (Sati P. Bandyopadhyay, Alan Guoming Huang, Tony S. Wirjanto, 2010). https://www.researchgate.net/profile/Tony_Wirjanto/publication/242582423_The_Accrual_Volatility_Anomaly/links/00463528ebc28f3cb0000000.pdf
- Found by: openalex (`title:the accrual volatility anomaly`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is the volatility of accruals, which is built from quarterly earnings and cash-flow statements. No free daily price series can supply or approximate that, so the strategy is listed for reference only.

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
      `python -m pipeline review accrual-volatility-ls-bandyopadhyay-2010 --match yes` (or `--match no --note "..."`)
