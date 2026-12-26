# Worst-Case Correlation Allocation between Equity and Treasury Futures (`ambiguous-corr-fouque-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Portfolio Optimization with Ambiguous Correlation and Stochastic Volatilities (Jean‐Pierre Fouque, Chi Seng Pun, Hoi Ying Wong, 2016). https://doi.org/10.1137/15m1032533
- Found by: openalex (`doi:10.1137/15m1032533`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, a two-risky-asset allocation that assumes the worst correlation within an uncertainty range, can be computed from daily prices. The option-implied volatility correction cannot, so it is dropped and documented.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Asset 1 is ES=F and asset 2 is ZN=F. Drop dates where either price is missing before computing returns. The prices are back-adjusted, so use returns only. Compute rho_low and rho_high first, clip them to [-0.95, 0.95], then clip r into that range; this guarantees 1 - rho^2 > 0. If either sigma is zero or any input is not finite, return zero weights. Rolling correlations: 503 daily returns with a 63-session window give 441 values.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ambiguous-corr-fouque-2016 --match yes` (or `--match no --note "..."`)
