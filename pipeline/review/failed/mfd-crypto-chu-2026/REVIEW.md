# Machine Forecast Disagreement in Cryptocurrencies (Long Low-Disagreement, Short High-Disagreement) (`mfd-crypto-chu-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Machine Forecast Disagreement in the Cryptocurrency Market (Gang Chu, Dehua Shen, Zhaobo Zhu, 2026). https://doi.org/10.1017/s0022109026103408
- Found by: openalex (`doi:10.1017/s0022109026103408`); text used: full text (https://jfqa.org/wp-content/uploads/2026/07/26316_Machine_Forecast_Disagreement.pdf), read in memory, references and proofs removed (9,970 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and reports weekly long-short decile portfolios sorted on machine forecast disagreement, and 38 of its 40 inputs can be built from daily crypto prices and volume with forests trained inside the price window. It is a loose copy: there is no market capitalisation, and the universe is a few dozen surviving coins instead of about 3,000.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section II, Data and Variables; Internet Appendix IE4 on stablecoins); our own choice: Sunday week end, testing volume on the decision day, USDT as the only stablecoin in the list, no market-cap floor
- Rule 2: found in the paper (Appendix A, Size, Mom and Reversal variables); our own choice: Maximum price taken from daily closes; age counted from the first price in our data
- Rule 3: found in the paper (Appendix A, Volume and Liquidity variables); our own choice: Unit volume derived as dollar volume divided by close
- Rule 4: found in the paper (Appendix A, variable 25 RETVOL)
- Rule 5: found in the paper (Appendix A, variables 18-22, 29 and 32-34); our own choice: Equal-weighted market proxy, zero risk-free rate, Scholes-Williams beta reading, same window for the Scholes-Williams and Dimson betas
- Rule 6: found in the paper (Section II.A, MFD Construction); our own choice: Missing values set to 0; dropping the two market-cap characteristics
- Rule 7: found in the paper (Section II.A, MFD Construction); our own choice: Re-fit calendar anchor and minimum of 10 coins per training week
- Rule 8: found in the paper (Section II.A, MFD Construction); our own choice: Fixed characteristic draw and seeds, minimum leaf size, 32 split bins
- Rule 9: found in the paper (Section II.A, equation 7)
- Rule 10: found in the paper (Section III.A, Univariate Portfolio Analysis); our own choice: Decile size rounding and minimum of 10 eligible coins
- Rule 11: found in the paper (Section III.A, Table 3 discussion)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules end the 90-day risk window at the decision day. Appendix A estimates beta, beta squared, idiosyncratic volatility, downside and upside beta, price delay, total and idiosyncratic skewness and co-skewness on the 90 days before the formation week. End these windows at d-7. (the paper: "the previous 90 days before the portfolio")
- Stablecoins are left out, although the paper's main sample includes them and excludes them only as a robustness test. Neither the data nor the engine forces this. Add the available stablecoins (e.g. USDT, USDC) to the universe, subject to the same price, volume and history filters. (the paper: "perform a robustness test by excluding stablecoins.")

## Notes from extraction to coding
Speed: 100 forests x 2000 trees per fit cannot be built one tree and one node at a time in Python. Pre-bin the ranked features into 32 integer bins and grow all 2000 trees of one forest together, level by level, using np.bincount over (tree, node, candidate feature, bin) to get counts and target sums. Keep the paper's tree count.

Determinism: seed each investor's characteristic draw from its index k alone, and each forest from (k, fit date). The result on a date must not depend on which earlier dates were called. Cache fitted forests by fit date and weekly characteristic cross-sections by week-end date.

Fit date: the latest Sunday on the 12-week grid (anchored 2015-01-04) that is on or before the decision date. The training pairs are (characteristics at week s, return from s to s+7 days) for the 104 weeks s ending at fit date - 7 days. No data after the fit date may enter a fit.

Rows: only coins eligible in week s with a next-week return. Apply the eligibility test as of week s.

Longer-window statistics (rule 5): slice the daily returns dated d-96 to d-7 inclusive (90 calendar days), for both the coin and the market. All leads and lags (Scholes-Williams, Dimson, delay) stay inside that slice, so observations without a full set of offsets are dropped. Require at least 60 valid daily returns, otherwise missing. The weekly characteristics (rule 4) and the Amihud terms still run up to d.

Bootstrap size per tree: round(0.05 x number of training rows). Splits per node: max(1, round(0.1 x 24)) = 2 candidate features drawn independently for each node. A node with no valid split is a leaf. A leaf predicts the mean target of its bootstrap rows.

Data edge cases: treat zero or missing volume as missing, so that logs and Amihud terms never produce infinities. A zero standard deviation (possible for USDT) gives a missing MAXVOL and log-std, and a subset with zero market variance gives a missing beta. Do not forward-fill prices over long gaps. A coin with no close on the decision date is not eligible. USDT is treated like every other coin in the ranks, the market mean, training and the decile sort.

Ranking: use average ranks for ties and map rank r of m to 2*(r-1)/(m-1) - 1. Break MFD ties by ticker order. Winsorise the target with np.percentile (linear interpolation) within each week.

Before 104 qualifying training weeks exist, return all zeros.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: KNC-USD is priced only from 2021-07-28: with lookback 1180 the backtest could start only 2024-10-21, leaving 2.2 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review mfd-crypto-chu-2026 --match yes` (or `--match no --note "..."`)
