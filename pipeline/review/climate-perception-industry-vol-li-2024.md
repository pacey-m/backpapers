# Climate Risk Perception and Industry Return Volatility in Chinese Stocks (`climate-perception-industry-vol-li-2024`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Industry return volatility and spillover effects in stock market under climate risk perception (Yong Li, Xingyi Wang, Tong Niu, Janice Wang, 2024). https://doi.org/10.1080/00036846.2024.2418435
- Found by: openalex (`doi:10.1080/00036846.2024.2418435`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is a Climate Risk Perception Index built from investor attention and search data in China, which no free daily price series can supply. The abstract also gives no explicit trading rule, only the finding that climate attention raises short-term industry returns.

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
      `python -m pipeline review climate-perception-industry-vol-li-2024 --match yes` (or `--match no --note "..."`)
