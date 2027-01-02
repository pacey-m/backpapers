# Momentum Decile Long-Short (12-2, Gross-Return Weighted) on S&P 500 Stocks (`momentum-decile-ls-chu-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Causal Effect of Limits to Arbitrage on Asset Pricing Anomalies (Yongqiang Chu, David A. Hirshleifer, Liang Ma, 2020). https://doi.org/10.1111/jofi.12947
- Found by: openalex (`doi:10.1111/jofi.12947#momentum-decile-long-short-11-1-1`); text used: full text (https://www.nber.org/papers/w24144.pdf), read in memory, references and proofs removed (6,944 characters)
- One of several strategies in this paper: Momentum decile long-short (11-1-1): Monthly, buy the top decile and short the bottom decile of S&P 500 stocks ranked on the return from month t-12 to t-2, weighting by the prior month's gross return.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a monthly 11-1-1 momentum decile long-short with gross-return weights and reports its return, and it needs only daily prices of US stocks. It is a single-signal strategy rather than the library's multi-anomaly composites, so it is not a near-copy of them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, Anomaly 1: Momentum); our own choice: S&P 500 members as the universe, and deciding on the last session of the month.
- Rule 2: found in the paper (Appendix A.1, Anomaly 1: Momentum (RET)); our own choice: Excluding members that lack any of the needed month-end closes.
- Rule 3: found in the paper (Section 3.3, Summary of Anomaly Returns); our own choice: floor(N/10) stocks per leg and ties broken by ticker.
- Rule 4: found in the paper (Section 3.3, paragraph on gross-return weighting)
- Rule 5: found in the paper (Section 3.2, introduction to the anomalies); our own choice: Each leg is sized at 100% of NAV.
- Rule 6: found in the paper (Section 3.2, Anomaly 1: Momentum)

## Notes from extraction to coding
Build month-end closes by taking the row of the last session in each calendar month of the history passed in (the decision date is the latest one). With m = the current month-end, signal = P[m-1]/P[m-12] - 1 and weight basis = P[m]/P[m-1]. At least 13 month-end rows are needed; otherwise hold nothing. Restrict to the members on the decision date. Require finite, positive closes at m-12, m-1 and m, without forward-filling a missing month-end price. Sort by (signal, ticker) for a deterministic order; the bottom n = N // 10 are short and the top n are long. If n < 1, hold nothing. Normalise the gross-return weights separately in each leg to +1.0 and -1.0, and make sure floating-point rounding does not push the sum of absolute weights above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-decile-ls-chu-2020 --match yes` (or `--match no --note "..."`)
