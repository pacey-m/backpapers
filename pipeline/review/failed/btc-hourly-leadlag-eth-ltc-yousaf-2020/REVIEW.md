# Hourly DCC-GARCH Hedged Pairs of Bitcoin, Ethereum and Litecoin (`btc-hourly-leadlag-eth-ltc-yousaf-2020`)

- Outcome: **failed** on 2026-12-31 (AI-generated, unverified)
- Paper: The COVID-19 outbreak and high frequency information transmission between major cryptocurrencies: Evidence from the VAR-DCC-GARCH approach (Imran Yousaf, Shoaib Ali, 2020). https://doi.org/10.1016/j.bir.2020.10.003
- Found by: openalex (`doi:10.1016/j.bir.2020.10.003`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC7550079/), read in memory, references and proofs removed (6,750 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right: the paper's portfolio rule is the pairwise minimum-variance hedge (long one coin, short the conditional hedge ratio of the other), not a trade on the sign of a VAR forecast. It can be built from hourly Coinbase bars of the three coins.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data); our own choice: Log returns, decisions at every full UTC hour, Coinbase bars.
- Rule 2: found in the paper (Section 2.1, VAR-DCC-GARCH model); our own choice: Ordinary least squares.
- Rule 3: found in the paper (Section 2.1, VAR-DCC-GARCH model); our own choice: Separate GARCH(1,1) per coin without spillover terms, variance targeting.
- Rule 4: found in the paper (Section 2.1, VAR-DCC-GARCH model)
- Rule 5: found in the paper (Section 3.1, Data); our own choice: Rolling 365-day window, monthly re-estimation and the minimum of 4,380 observations.
- Rule 6: found in the paper (Section 4.2, Optimal weights and hedge ratios)
- Rule 7: found in the paper (Section 4.2, Optimal weights and hedge ratios); our own choice: Holding all three pairs at once, one third each, netted by coin, with the gross limit.
- Rule 8: found in the paper (Section 4.2, Optimal weights and hedge ratios); our own choice: Trading at every hour with no filters.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The paper has no sign-of-VAR-forecast trading rule. Its portfolio rules are pairwise (BTC/ETH, BTC/LTC, ETH/LTC): risk-minimising weights, and hedges long x, short h_xy/h_yy of y, using time-varying conditional (co)variances. Replace the forecast trading with these, preferably the hedged version. (the paper: "a short position in cryptocurrency () can hedge a long position")

## Notes from extraction to coding
Decision times are "01:00" through "23:00" plus "close" (24:00 UTC). Build one aligned hourly table of the three coins that runs continuously across days. A return is valid only if both consecutive closes exist. Fit and filter only on rows where the returns of all three coins at t and t-1 are valid, skipping the others (the recursion carries on from the previous valid row). Request at least about 400 days of hourly history, so that the window ending at the previous month end is available. Parameters depend only on that window, so cache them by month; results must not depend on whether the cache is filled. Optimise with numpy only and deterministically, for example a coarse grid over (alpha, beta) and (a, b) followed by a small fixed-iteration Nelder-Mead or successive grid refinement, rejecting points that break the constraints. Scale returns by 100 before fitting for numerical stability (hedge ratios are unaffected). Start h at the window's sample variance and Q at S. Filter from the start of the estimation window through the latest bar, then take one step ahead for H. If the latest bar is missing for any coin, return no change.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 9600 60Min bars needs 8856 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-hourly-leadlag-eth-ltc-yousaf-2020 --match yes` (or `--match no --note "..."`)
