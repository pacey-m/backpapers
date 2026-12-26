# Ridge Markowitz Portfolio of Nonlinear Price Characteristics (`ridge-markowitz-chernov-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Hidden Sharpe Ratio (Mikhail Chernov, Bryan T. Kelly, Semyon Malamud, Johannes Schwab, 2026). https://doi.org/10.2139/ssrn.7679420
- Found by: ssrn (`doi:10.2139/ssrn.7679420`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract refers to ridge-regularized Markowitz portfolios over stock characteristics and finds that nonlinear weights beat linear ones, which can be tested as a long-short portfolio on S&P 500 stocks using price-based characteristics. It is a loose proxy, because the paper's main contribution is an estimator of the maximal Sharpe ratio and its characteristic set needs data we do not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Month-end sessions are the last session of each calendar month within the history passed in. The decision date t is the last row.
- Eligibility is evaluated separately at each formation date s (253 closes P[s-252..s] all non-missing) among the columns present at t.
- The history is at most about 700 sessions, so the number of usable months is limited by it (about 21). At the start of 2018, about 11 months are available.
- Daily factor returns after s use simple returns P[d]/P[d-1]-1, with NaN set to 0.
- Solve with np.linalg.solve(S + z*np.eye(44), mu); use ddof=1 for S. If z is 0 or not finite, return all-zero weights.
- Beta is cov(stock, market)/var(market), where market is the equal-weighted mean of the eligible stocks' returns over the same 252 days.
- If fewer than 50 stocks are eligible at a formation date, skip that month; at t, hold cash.
- No randomness is used.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ridge-markowitz-chernov-2026 --match yes` (or `--match no --note "..."`)
