# Post-Earnings Drift and Accrual Portfolios on Russian Stocks (`pead-accruals-russia-galvik-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Аномалия дрейфа доходности акций после объявления прибыли и аномалия начислений: оценка эффективности формирования инвестиционных портфелей на российском рынке акций (Nikita E. GAL’VIK, 2026). https://doi.org/10.34925/eip.2026.193.8.193
- Found by: openalex (`doi:10.34925/eip.2026.193.8.193`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. Both signals need data that daily prices cannot supply: earnings surprises and announcement dates for PEAD, and balance-sheet accruals for the accrual anomaly. The universe is also 30 Russian stocks, which the free engine does not cover.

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
      `python -m pipeline review pead-accruals-russia-galvik-2026 --match yes` (or `--match no --note "..."`)
