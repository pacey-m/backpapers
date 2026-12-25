# Market-Hedged Mean-Variance Portfolio of Four Tech Stocks (`tech-mean-variance-clifford-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Evaluation of Portfolio Risk, Performance, and Diversification: Evidence from AAPL, Amazon, GOOG, META, and SPY (Pedro Clifford, 2026). https://doi.org/10.2139/ssrn.7672142
- Found by: ssrn (`doi:10.2139/ssrn.7672142`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a mean-variance (maximum Sharpe) allocation over AAPL, AMZN, GOOG, META and SPY using 252 days of daily returns, which can be computed from free daily prices. It is an allocation scheme with no separate trading signal, so it is built in a market-hedged form.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Solve the long-only max-Sharpe problem exactly and deterministically: loop over all 31 non-empty subsets of the five assets; for each, solve z = solve(cov_sub, mean_sub) (use numpy.linalg.lstsq or pinv if singular); keep it only if all z > 0; set w = z / sum(z); pick the candidate with the highest w·mean / sqrt(w' cov w). If any mean is positive, at least one candidate (a single asset) exists. If fewer than 253 valid closes are available for any of the five tickers, return all zeros. The optimised SPY weight is not added to the hedge: final SPY weight = -sum(w_i * beta_i) over the four stocks only. If the optimiser puts everything in SPY, all positions are zero. Apply the gross cap of 2 after computing the hedge.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tech-mean-variance-clifford-2026 --match yes` (or `--match no --note "..."`)
