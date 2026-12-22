# Five-Factor Profitability and Investment Long-Short Portfolios in Pakistan (`ff5-profitability-investment-pakistan-ali-2019`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: The Five-Factor Asset Pricing Model Tests and Profitability and Investment Premiums: Evidence from Pakistan (Fahad Ali, Muhammad Usman Khurram, Yuexiang Jiang, 2019). https://doi.org/10.1080/1540496x.2019.1650738
- Found by: openalex (`doi:10.1080/1540496x.2019.1650738`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signals are the profitability (RMW) and investment (CMA) factors, which are sorted on accounting data for Pakistani stocks. Neither the accounting data nor a Pakistani stock universe is available from free daily prices, and no Pakistan-listed ETF trades from 2018.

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
      `python -m pipeline review ff5-profitability-investment-pakistan-ali-2019 --match yes` (or `--match no --note "..."`)
