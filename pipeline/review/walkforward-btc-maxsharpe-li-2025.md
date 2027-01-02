# Walk-Forward Maximum-Sharpe Portfolio with Bitcoin, Stocks and Gold (`walkforward-btc-maxsharpe-li-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Application of Bitcoin in Investment Strategy (H. C. Li, 2025). https://doi.org/10.4236/me.2025.162014
- Found by: openalex (`doi:10.4236/me.2025.162014#walk-forward-maximum-sharpe-portfolio-with-bitcoin`); text used: full text (https://www.scirp.org/pdf/me2025162_47203903.pdf), read in memory, references and proofs removed (3,840 characters)
- One of several strategies in this paper: Walk-forward maximum-Sharpe portfolio with bitcoin: Long-only maximum-Sharpe weights over bitcoin, SPY, GLD and QQQ, estimated on past monthly returns with a zero risk-free rate and applied to the following year. Bitcoin would have to be proxied by GBTC, since a crypto pair cannot be mixed with ETFs, and the weights are reset monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies maximum-Sharpe weights from past data to the following period for a bitcoin, SPY, GLD and QQQ portfolio, and this can be built with GBTC standing in for bitcoin. Adding bitcoin makes it meaningfully different from the SPY, QQQ and gold entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.96, annual return: None, annual vol: None
- Where: Table 9, p. 320 area (Section 4.5), row SPY + GLD + QQQ + BTC (weights GLD 0.59, QQQ 0.32, BTC 0.09). This is an in-sample optimum on the full sample, not the walk-forward test, for which the paper gives no figures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction, p. 302); our own choice: GBTC as the bitcoin proxy; long-only and fully invested are inferred from the reported weights
- Rule 2: found in the paper (Section 3.2, p. 308)
- Rule 3: found in the paper (Section 5.1, p. 322); our own choice: calendar-year periods, expanding window starting January 2017
- Rule 4: found in the paper (Section 4.7, p. 318); our own choice: annualisation from monthly returns; cash if no asset has a positive mean
- Rule 5: found in the paper (Section 4.7, p. 317); our own choice: a period is a calendar year
- Rule 6: our own choice: monthly reset to target weights and execution at the next close

## Notes from extraction to coding
Month-end decisions only. Let Y = decision year if the decision month is December, otherwise decision year - 1. Use monthly returns dated January 2017 through December Y; this needs the December 2016 month-end close, so request history back to then. The first live decision (end of December 2017) has 12 monthly returns. Recomputing from the same truncated sample at each month gives identical weights during a year, so no state is needed.

Solve the long-only maximum Sharpe problem exactly and deterministically: for each of the 15 non-empty subsets of the four assets, compute x = solve(cov_S, mean_S). Keep it only if every element of x is >= 0 (within 1e-12) and sum(x) > 0, then set w = x / sum(x). Among the feasible candidates choose the one with the highest mean'w / sqrt(w'cov w). Use the sample covariance (ddof=1) and skip singular subsets. If all four means are <= 0, return zero weights. Assets with zero weight get weight 0 explicitly.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review walkforward-btc-maxsharpe-li-2025 --match yes` (or `--match no --note "..."`)
