# Bull-Regime Probability Trend Filter on BTC and ETH (`regime-prob-trend-crypto-dai-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Trend Following Trading under a Regime Switching Model (Min Dai, Qi Zhang, Qiji Jim Zhu, 2010). https://doi.org/10.1137/090770552
- Found by: openalex (`doi:10.1137/090770552#regime-probability-trend-on-crypto`); text used: abstract only (open-access PDF: HTTP 403 for https://epubs.siam.org/doi/pdf/10.1137/090770552)
- One of several strategies in this paper: Regime-probability trend on crypto: Apply the same two-state filter and hysteresis rule, with drifts and volatility scaled to 365 days, to BTC-USD and ETH-USD, long or cash, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a two-state (bull/bear) filtered-probability trend rule with two thresholds, which can be implemented on daily BTC-USD and ETH-USD closes. Parameters are not given, so they are fixed by assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the filter from scratch on each call using the available window (ETH-USD history is shorter, which is fine). If a coin has fewer than 21 returns, weight 0. Use log returns. Weight 0.5 per coin when its replayed state is long, else 0. Return the full target weights each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-prob-trend-crypto-dai-2010 --match yes` (or `--match no --note "..."`)
