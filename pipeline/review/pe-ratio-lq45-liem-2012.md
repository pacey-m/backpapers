# Low versus High PE Portfolios in Indonesian LQ45 Stocks (`pe-ratio-lq45-liem-2012`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Price Earnings Ratio and Stock Return Analysis (Evidence from Liquidity 45 Stocks Listed in Indonesia Stock Exchange) (Pei Fun Liem, Sautma Ronni Basana, 2012). https://doi.org/10.9744/jmk.14.1.7-12
- Found by: openalex (`doi:10.9744/jmk.14.1.7-12`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the trailing price-to-earnings ratio of Indonesian LQ45 stocks, which needs reported earnings. Free daily price series cannot supply this, and the LQ45 stocks are not in the S&P 500 universe.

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
      `python -m pipeline review pe-ratio-lq45-liem-2012 --match yes` (or `--match no --note "..."`)
