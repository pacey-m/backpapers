# China Size and Earnings-Price Value Factors (`china-size-value-ep-liu-2019`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Size and value in China (Jianan Liu, Robert F. Stambaugh, Yu Yuan, 2019). https://doi.org/10.1016/j.jfineco.2019.03.008
- Found by: openalex (`doi:10.1016/j.jfineco.2019.03.008`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X19300625/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signals are an earnings-price ratio and market-cap sorts across all Chinese A-share stocks, which need accounting data and a China stock universe. Neither is available from free daily prices of ETFs, S&P 500 members, futures, FX or crypto.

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
      `python -m pipeline review china-size-value-ep-liu-2019 --match yes` (or `--match no --note "..."`)
