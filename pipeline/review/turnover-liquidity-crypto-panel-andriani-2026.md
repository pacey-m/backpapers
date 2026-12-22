# Turnover-Based Liquidity and Crypto Returns (Random-Effects Panel) (`turnover-liquidity-crypto-panel-andriani-2026`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Market Liquidity and Trading Volume Relate to Returns of Major Cryptocurrencies: Random-Effects Panel Evidence for 2021–2024 (Andriani Andriani, Bambang Hermantoro, Fajri Akbar, 2026). https://doi.org/10.37641/jiakes.v14i6.5344
- Found by: openalex (`doi:10.37641/jiakes.v14i6.5344`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is the log turnover ratio (daily USD volume over market cap) and daily USD volume, and the engine has no volume or market-cap series. The reported link is also contemporaneous and not a predictive trading rule.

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
      `python -m pipeline review turnover-liquidity-crypto-panel-andriani-2026 --match yes` (or `--match no --note "..."`)
