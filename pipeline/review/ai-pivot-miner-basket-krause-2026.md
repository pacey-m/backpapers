# Equal-Weighted Basket of Bitcoin Miners Pivoting to AI/HPC (`ai-pivot-miner-basket-krause-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: From Bitcoin Mining to AI Infrastructure: Historical Equity Returns and Risk-adjusted Performance, 2022-2026 (David Krause, 2026). https://doi.org/10.2139/ssrn.7704941
- Found by: ssrn (`doi:10.2139/ssrn.7704941`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper studies an equal-weighted, quarterly rebalanced basket of Bitcoin miners that pivoted to AI/HPC, which can be held with daily prices of US-listed miner stocks. We only have the abstract and the firm list is not given, so the constituents and details are our assumptions and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use rebalance 'M'. Return new weights only when the decision date's month is 3, 6, 9 or 12, or on the very first call. Otherwise return 'no change'. All four tickers have prices from April 2022 or earlier and no lookback is needed, so the backtest is limited only by the youngest ticker (APLD, listed in April 2022). If a ticker has a missing price on a decision date, split the weight equally among the tickers that do have a price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ai-pivot-miner-basket-krause-2026 --match yes` (or `--match no --note "..."`)
