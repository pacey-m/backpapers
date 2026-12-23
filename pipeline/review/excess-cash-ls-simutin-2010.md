# Excess Cash Decile Long-Short (`excess-cash-ls-simutin-2010`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Excess Cash and Stock Returns (Mikhail Simutin, 2010). https://doi.org/10.1111/j.1755-053x.2010.01109.x
- Found by: openalex (`doi:10.1111/j.1755-053x.2010.01109.x`); text used: open-access PDF (https://utoronto.scholaris.ca/bitstreams/0ba69546-f070-48d8-9fa4-9365495c745d/download), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is a regression residual of cash-to-assets on accounting variables (market-to-book, capex, working capital, leverage, R&D, cash flow, industry cash-flow volatility), so it needs Compustat fundamentals that no free daily price series can supply, even approximately.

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
      `python -m pipeline review excess-cash-ls-simutin-2010 --match yes` (or `--match no --note "..."`)
