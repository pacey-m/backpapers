# Price-Based Firm Characteristic Composite Long-Short (S&P 500) (`char-composite-ls-sp500-jiang-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Firm Characteristics and Chinese Stocks (Fuwei Jiang, Guohao Tang, Guofu Zhou, 2018). https://doi.org/10.3724/sp.j.1383.304014
- Found by: openalex (`doi:10.3724/sp.j.1383.304014`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2096232019300319/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It says that trading-friction, momentum and profitability characteristics predict returns, so I implement a price-only composite of those signals as a long-short S&P 500 strategy. The profitability and turnover characteristics need data the engine lacks.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only stocks with full 252+ session history in the window. Skip NaN returns. If fewer than 50 eligible stocks, hold no change/flat. Decile size = floor(n/10), at least 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review char-composite-ls-sp500-jiang-2018 --match yes` (or `--match no --note "..."`)
