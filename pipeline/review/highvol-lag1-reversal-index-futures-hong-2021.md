# High-Volatility Lag-1 Reversal on US Equity Index Futures (`highvol-lag1-reversal-index-futures-hong-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: COVID-19 and instability of stock market performance: evidence from the U.S. (Hui Hong, Zhicun Bian, Chien‐Chiang Lee, 2021). https://doi.org/10.1186/s40854-021-00229-1
- Found by: openalex (`doi:10.1186/s40854-021-00229-1#high-vol-lag-1-reversal-on-equity-index-futures`); text used: open-access PDF (https://jfin-swufe.springeropen.com/counter/pdf/10.1186/s40854-021-00229-1), read in memory
- One of several strategies in this paper: High-vol lag-1 reversal on equity index futures: The same regime-gated rolling lag-1 regression reversal rule, applied daily to ES=F, NQ=F and YM=F with equal weights and a gross exposure cap of 1.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's finding is that lag-1 return predictability (a negative coefficient on the lagged return) rises sharply in the high-volatility regime. This can be turned into a regime-gated daily reversal rule on equity index futures, using only daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple returns computed from the back-adjusted futures prices. The OLS can be done in closed form: beta = cov(x, y) / var(x), alpha = mean(y) - beta * mean(x), with x = r_{t-1} and y = r_t over the last 120 pairs (the most recent pair has y = r_today). The forecast then uses r_today as x. If var(x) is 0, set signal 0. Return a full weight vector every day (no 'no change' needed). With fewer than 300 sessions of returns, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review highvol-lag1-reversal-index-futures-hong-2021 --match yes` (or `--match no --note "..."`)
