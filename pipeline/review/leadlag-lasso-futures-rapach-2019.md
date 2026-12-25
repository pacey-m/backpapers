# Cross-Market Lead-Lag LASSO on Futures (`leadlag-lasso-futures-rapach-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Industry Return Predictability: A Machine Learning Approach (David E. Rapach, Jack Strauss, Jun Tu, Guofu Zhou, 2019). https://doi.org/10.3905/jfds.2019.1.3.009
- Found by: openalex (`doi:10.3905/jfds.2019.1.3.009#cross-market-lead-lag-lasso-on-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-market lead-lag LASSO on futures: Monthly, forecast each future's next-month return from last month's returns of all markets with the same post-LASSO model, then go long the top fifth and short the bottom fifth. Markets: ES=F, NQ=F, RTY=F, ZT=F, ZF=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's lagged cross-return LASSO forecast and long-short sort need only past prices, so it can be applied to futures across asset classes. This differs from the industry-rotation main entry in both instruments and return drivers.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Use only numpy, pandas and math. Implement LASSO by cyclic coordinate descent, warm-starting along the lambda grid from large to small. Use a fixed tolerance (for example 1e-7 on the largest coefficient change) and at most 1000 sweeps.
- Standardise with the population standard deviation (ddof=0), so each column has (1/n)*x'x = 1. A predictor with zero variance gets coefficient 0.
- lambda_max = max|X'y_centred|/n. If it is 0, use the mean forecast.
- The all-zero solution (k=1) is a candidate. Skip any lambda with more than 10 non-zeros or with n-k-1 <= 0. Ties in AICc go to the larger lambda.
- Apply the training means and standard deviations to the latest month's returns before forecasting, or refit the post-LASSO OLS on raw returns; both give the same result. Use np.linalg.lstsq.
- n pairs need n+1 monthly returns, that is n+2 month-end closes (32 for n=30). Drop a partial first month at the start of the history window only if it has no usable close. The first month-end in the window is still a valid price.
- The current month's month-end price is the decision-date close. A market with no close within that calendar month, or a non-positive price, has no valid return for that month.
- Break ranking ties by the order of the instrument list.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review leadlag-lasso-futures-rapach-2019 --match yes` (or `--match no --note "..."`)
