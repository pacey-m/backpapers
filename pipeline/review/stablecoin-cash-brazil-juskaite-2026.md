# Brazil Equity Portfolio with a Stablecoin-Like Cash Slice (`stablecoin-cash-brazil-juskaite-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Investigation of the Impact of Stablecoins as Cash Equivalent Instruments in Brazil Stocks’ Portfolios (Lina Juškaitė, Rima Tamošiūnienė, 2026). https://doi.org/10.13165/ie-26-20-2-01
- Found by: openalex (`doi:10.13165/ie-26-20-2-01`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper has no trading signal. It tests fixed-weight Brazilian stock portfolios with a stablecoin slice that acts as cash. The engine cannot mix crypto with ETFs, so the closest test is a fixed Brazil equity ETF weight with the rest held as idle cash, which is what a USD stablecoin amounts to.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return a constant weight of 0.8 for EWZ on each monthly rebalance date. The remaining 0.2 stays in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stablecoin-cash-brazil-juskaite-2026 --match yes` (or `--match no --note "..."`)
