# Beta-Hedged Maximum-Sharpe Basket of Technology-Like Stocks (`hedged-max-sharpe-tech-vuyyuru-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Empirical Evaluation of Portfolio Optimisation in US Technology Equities (Amulya Vuyyuru, 2026). https://doi.org/10.2139/ssrn.7808838
- Found by: ssrn (`doi:10.2139/ssrn.7808838#hedged-maximum-sharpe-technology-portfolio`); text used: abstract only (no open full text)
- One of several strategies in this paper: Hedged maximum-Sharpe technology portfolio: Each month, take the six S&P 500 members most correlated with XLK, set long-only weights that maximise the trailing 252-session Sharpe ratio, and hedge the basket's beta with a short SPY position.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal (correlation with XLK, long-only maximum-Sharpe weights and a SPY beta hedge) needs only daily closes. The abstract's own version is unhedged and uses a fixed hand-picked list, so this point-in-time, market-hedged version is a loose but testable derivative with a distinct return stream.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Exclude the XLK and SPY columns from the stock candidates. Require no NaN in the last 253 rows for a stock, and compute returns without forward-filling. If XLK or SPY lacks the full window, or fewer than six stocks are eligible, return all-zero weights.

Solve the maximum-Sharpe problem exactly by enumerating all 63 non-empty subsets of the six stocks. For each subset S, solve z = pinv(Sigma_S) @ mu_S. Keep the subset only if every element of z is strictly positive, normalise w = z / sum(z), and compute mu'w / sqrt(w'Sigma w). Pick the highest value. Single-stock subsets with a positive mean are always feasible, so a solution exists whenever any mean is positive.

Guard against floating-point gross exposure slightly above 2, for example by multiplying k by 0.9999 when k < 1. The first decision needs no special handling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hedged-max-sharpe-tech-vuyyuru-2026 --match yes` (or `--match no --note "..."`)
