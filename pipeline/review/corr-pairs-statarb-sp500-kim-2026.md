# Correlation-Selected Pairs Trading on S&P 500 Stocks (`corr-pairs-statarb-sp500-kim-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Behavioral Economics in the Stock Market: The Deviation From Expected Utility Theory (Michael Kim, 2026). https://doi.org/10.2139/ssrn.7728861
- Found by: ssrn (`doi:10.2139/ssrn.7728861#statistical-arbitrage-pairs-within-s-p-500-sectors`); text used: abstract only (no open full text)
- One of several strategies in this paper: Statistical arbitrage pairs within S&P 500 sectors: Market-neutral pairs trading on point-in-time S&P 500 members: pick highly correlated same-sector pairs over a formation window, go long the cheap leg and short the rich leg when the spread z-score passes about ±2, and close the trade when it reverts. Rebalanced daily. The paper reports this as the only strategy with a positive Sharpe in all nine regimes.
- Model: claude-opus-5-5
- Decision: replicate. Pairs trading needs only daily closes of stocks, so it can be tested on point-in-time S&P 500 members. Sector labels are not available, so pairs are chosen by return correlation, which in practice mostly picks same-industry stocks. Only the abstract is available, so every parameter is an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep the strategy stateless. On each call, find the most recent month-end formation date strictly before today. If today is itself the last session of a month, the formation for the next month happens today: treat today as the formation date, return the positions implied by the new pairs on today's z, and use the same replay rule with zero prior sessions. Recompute the pairs from the price window, then replay the z-path from the session after the formation date to today to find each pair's state. This makes the result deterministic and reproducible. Correlation: use numpy on the (252 x N) log-return matrix and take only the upper triangle (np.triu_indices with k=1). Break ties in correlation by ticker order. If sd == 0 or is NaN, skip the pair. For the very first decisions, before 253 sessions of history exist, return all-zero weights. When fewer than 20 valid pairs exist, trade the ones found.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review corr-pairs-statarb-sp500-kim-2026 --match yes` (or `--match no --note "..."`)
