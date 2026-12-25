# Distance-Method Pairs Trading in S&P 500 Stocks (`pairs-trading-gatev-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Pairs Trading: Performance of a Relative-Value Arbitrage Rule (Evan Gatev, William Nelson Goetzmann, K. Geert Rouwenhorst, 2006). https://doi.org/10.1093/rfs/hhj020
- Found by: openalex (`doi:10.1093/rfs/hhj020`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The distance-method pairs rule needs only daily stock prices, so it can be tested on point-in-time S&P 500 members. Only the abstract was available, so the standard, widely documented specification is used.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep the function stateless: on each call, rebuild all six portfolios from the price history (about 380 sessions are needed). Take month-ends as the last session in the history for each calendar month before t's month. Do not treat t itself as a formation date. If fewer than 252 sessions precede a formation date, that portfolio stays in cash.

Compute all pairwise distances with matrix algebra: D = s[:,None] + s[None,:] - 2*X.T@X, where s is the column sum of squares. Use only the upper triangle. Break ties by ticker order. Cache formation results only if the key includes the formation date and the exact eligible column set.

The previous-session state must be computed with the same columns as today's, by taking the state one step earlier in the replay. On the first session of a month, the previous session's state uses the previous set of six portfolios.

Also return the target, not 'no change', when the set of tickers actually held differs from the set with non-zero target weight. This covers the first call and names that have left the index. An empty target after holding positions must close them all.

Do not forward-fill missing prices in the eligibility test.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pairs-trading-gatev-2006 --match yes` (or `--match no --note "..."`)
