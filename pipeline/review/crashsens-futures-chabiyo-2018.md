# Crash-Sensitivity Premium across Non-Equity Futures (`crashsens-futures-chabiyo-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Crash Sensitivity and the Cross Section of Expected Stock Returns (Fousseni Chabi-Yo, Stefan Ruenzi, Florian Weigert, 2018). https://doi.org/10.1017/s0022109018000121
- Found by: openalex (`doi:10.1017/s0022109018000121#crash-sensitivity-sort-across-futures`); text used: open-access PDF (http://ux-tauri.unisg.ch/RePEc/usg/sfwpfi/WPF-1324.pdf), read in memory, references and proofs removed (16,852 characters)
- One of several strategies in this paper: Crash-sensitivity sort across futures: Monthly, estimate each future's lower tail dependence with ES=F from one year of daily returns, using equity-external markets (Treasuries, energy, metals, grains, softs, livestock and currency futures). Go long the third with the highest dependence and short the third with the lowest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Lower tail dependence with the E-mini S&P 500 can be computed from one year of daily futures returns. Sorting equity-external futures on it is a cross-asset long-short test that trades different instruments from the stock-based main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0432, annual vol: None
- Where: Table 4, Panel A and introduction: value-weighted strong-minus-weak LTD quintile spread of 0.360% a month (4.32% a year) on US stocks, 1963-2012. It is not a futures result. The paper gives no Sharpe ratio or volatility for it.

## Notes from extraction to coding
- Compute returns on the price columns without forward-filling (pct_change(fill_method=None)). A return is missing if either of its two closes is missing. Treat non-finite returns as missing.
- Ranks and pseudo-observations are computed on the joint sample of each (future, ES=F) pair.
- Only numpy, pandas and math are allowed. Implement the standard normal quantile with a rational approximation (for example Acklam's) or by bisection on math.erf.
- For speed, precompute for each pair a (grid size x n) matrix of log densities for each of the three parts. Each M-step is then a matrix-vector product followed by argmax (first index on ties).
- Compute Clayton densities in log space. Use a log-sum-exp in the E-step, and handle zero weights without log(0) warnings.
- The survival Clayton uses the same theta grid evaluated at (1-u, 1-v).
- Guard against floating-point gross exposure marginally above 2 (for example multiply all weights by 1 - 1e-9).
- A held future with no close on the decision date is not eligible and gets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crashsens-futures-chabiyo-2018 --match yes` (or `--match no --note "..."`)
