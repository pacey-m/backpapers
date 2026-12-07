# Nifty Index Rebalancing Reversal (Long Deletions, Short Additions at the Close) (`nifty-rebalance-reversal-narayanan-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Paying at the Close: Index Rebalancing Costs for Passive Investors in India (Jay Narayanan, 2026). https://doi.org/10.2139/ssrn.7721618
- Found by: ssrn (`doi:10.2139/ssrn.7721618`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy trades Nifty 50 and Nifty Next 50 stocks around index-change dates. Those dates and the added and deleted names come from NSE review notices, which no free daily price series provides. The S&P 500 universe is no stand-in: it stops supplying a deleted stock's prices once the stock leaves the index, so the long leg in deleted names cannot be held.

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
      `python -m pipeline review nifty-rebalance-reversal-narayanan-2026 --match yes` (or `--match no --note "..."`)
