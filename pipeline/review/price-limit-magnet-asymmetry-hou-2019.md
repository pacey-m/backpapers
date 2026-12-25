# Price Limit Magnet and Spillover Effects in Shanghai Stocks (`price-limit-magnet-asymmetry-hou-2019`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Price Limits and Asymmetry of Price Dynamics—High Frequency Evidence from the Chinese Stock Market (Keqiang Hou, Xing Li, Wei Zhong, 2019). https://doi.org/10.1080/1540496x.2018.1553163
- Found by: openalex (`doi:10.1080/1540496x.2018.1553163`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's findings (volatility spillover and a downward magnet effect near the daily price limit in Shanghai stocks) depend on intraday Shanghai Stock Exchange data and on a limit-up/limit-down mechanism that US-listed ETFs and free daily prices do not have. The abstract gives no explicit trading rule, so any rule built on a China ETF would be invented rather than extracted.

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
      `python -m pipeline review price-limit-magnet-asymmetry-hou-2019 --match yes` (or `--match no --note "..."`)
