# Bayesian Yield-and-Volatility Market Timing (`bayes-predict-johannes-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Sequential Learning, Predictability, and Optimal Portfolio Returns (Michael Slater Johannes, Arthur G. Korteweg, Nicholas Polson, 2014). https://doi.org/10.1111/jofi.12121
- Found by: openalex (`doi:10.1111/jofi.12121`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, sizing a stock-market position from a yield-based return forecast, time-varying volatility and estimation risk, can be approximated with daily prices. A dividend yield inferred from SPY versus the S&P 500 price index stands in for the paper's net payout yield.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the EWMA variance recursively over every daily return in the history window, then sample it at month-ends. For the first 60 days the recursion simply starts from the seed. The current partial month counts as a month-end only because the decision date is the last session of the month. A pair (x_s, y_(s+1)) exists only where x_s is defined. With zero pairs the posterior equals the prior, so still trade if x_t exists (xbar then equals x_t when it is the only value). Use a 2x2 np.linalg.inv. ^IRX can be near zero or slightly negative, so use it as is. If ^IRX is missing at a month-end even after forward-filling, treat it as 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bayes-predict-johannes-2014 --match yes` (or `--match no --note "..."`)
