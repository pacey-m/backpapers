# Two-Factor Pair Trading on a Four-Coin Crypto Basket (`crypto-factor-pairs-figa-talamanca-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Common dynamic factors for cryptocurrencies and multiple pair-trading statistical arbitrages (Gianna Figà‐Talamanca, Sergio M. Focardi, Marco Patacca, 2021). https://doi.org/10.1007/s10203-021-00318-x
- Found by: openalex (`doi:10.1007/s10203-021-00318-x`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10203-021-00318-x.pdf), read in memory, references and proofs removed (9,262 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define a daily long-short rule on four cryptocurrencies and report its gains, and the signal needs only daily prices. It is a loose copy: the Bayesian estimator is replaced by a simpler state-space one, and fills are a day late because Monero has no intraday data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1)
- Rule 2: found in the paper (Section 4.1, footnote 3); our own choice: Eigenvector sign convention.
- Rule 3: found in the paper (Section 4.1); our own choice: Single filter and smoother pass with plug-in parameters instead of Bayesian estimation; AR(1) errors.
- Rule 4: found in the paper (Section 5, eq. (6)-(7))
- Rule 5: found in the paper (Section 5.1); our own choice: Form and 5% level of the Dickey-Fuller test.
- Rule 6: found in the paper (Section 5, Example 1)
- Rule 7: found in the paper (Section 5); our own choice: Spread sized in units of 1/b_i1 where the worked example uses unscaled prices; the estimation window as the history for sigma.
- Rule 8: found in the paper (Section 5.1, Table 6 discussion); our own choice: Picking c = 0.20 among the six values tested.
- Rule 9: found in the paper (Section 4.1, eq. (4)-(5)); our own choice: Gross exposure of 100% of NAV.
- Rule 10: found in the paper (Section 5, after Example 1)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules keep old positions when the forecast is inside the ±cσ band. The paper's dynamic backtest closes every portfolio the next day, and cumulative gain (eq. 11) counts only days with a new trade. So each position should last one day, with cash on no-signal days. "Hold current positions" appears in the single-step rule but conflicts with this. (the paper: "every long-short portfolio is liquidated on the following date")

## Notes from extraction to coding
Use the last 1096 rows on which all four coins have a price; forward-fill at most isolated gaps. Do not standardise the prices. PCA: numpy.linalg.eigh on the covariance of the demeaned window. State x = (f1, f2, e1, e2, e3, e4); transition T = diag(lambda1, lambda2, phi1..phi4) from no-constant AR(1) regressions on the starting factors and errors; Q = diag of the mean squared AR residuals; observation y = H x with H = [B, I4] and R = 0. Initial state mean zero, initial covariance diag of the window variances of the starting factors and errors. Use a Rauch-Tung-Striebel smoother and symmetrise covariance matrices. Price scales differ by orders of magnitude, so use numpy.linalg.solve rather than explicit inverses. The parameters are constant within a window, so the filter gain converges and may be held fixed once it has, to save time. Order of the daily decision: (1) correlation and stationarity check, returning all-zero weights if either fails; (2) ranking; (3) threshold test, returning all-zero weights inside the band. Never return 'no change'. If any |b_i1| < 1e-8, go to cash. A negative b_i1 for a non-BTC coin is kept as the formula gives it. Break ranking ties by universe order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-factor-pairs-figa-talamanca-2021 --match yes` (or `--match no --note "..."`)
