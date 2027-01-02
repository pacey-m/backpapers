# Gross-Return-Weighted 11-1-1 Momentum Deciles (`price-anomaly-combo-ls-chu-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Causal Effect of Limits to Arbitrage on Asset Pricing Anomalies (Yongqiang Chu, David A. Hirshleifer, Liang Ma, 2020). https://doi.org/10.1111/jofi.12947
- Found by: openalex (`doi:10.1111/jofi.12947#momentum-decile-long-short-11-1-1`); text used: full text (https://www.nber.org/papers/w24144.pdf), read in memory, references and proofs removed (6,944 characters)
- One of several strategies in this paper: Momentum decile long-short (11-1-1): Monthly, buy the top decile and short the bottom decile of S&P 500 stocks ranked on the return from month t-12 to t-2, weighting by the prior month's gross return.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines an 11-1-1 momentum decile long-short portfolio, weighted by gross return, and reports its monthly return. It can be computed in full from daily prices of US stocks, here on S&P 500 members instead of the paper's NYSE/AMEX pilot-program sample.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3); our own choice: The S&P 500 universe and the requirement of complete month-end prices
- Rule 2: found in the paper (Appendix A.1, Anomaly 1)
- Rule 3: found in the paper (Section 3.3); our own choice: Rounding the decile size down
- Rule 4: found in the paper (Section 3.3); our own choice: Sizing each leg at 100% of NAV
- Rule 5: found in the paper (Section 3.2, Anomaly 1)

## Notes from extraction to coding
Use month-end closes taken from the daily price frame (last session of each calendar month). With m0 = the decision month-end: signal = P[m-1] / P[m-12] - 1, and the weight basis = P[m0] / P[m-1]. This needs 13 month-end rows including the current one; only m0, m-1 and m-12 must be non-missing. Consider only current members (the columns given on the decision date). Decile size n = floor(N/10); break ties deterministically, for example by ticker. Return all zeros if history is insufficient or n < 1. Gross exposure is exactly 2; make sure rounding does not push it above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-anomaly-combo-ls-chu-2020 --match yes` (or `--match no --note "..."`)
