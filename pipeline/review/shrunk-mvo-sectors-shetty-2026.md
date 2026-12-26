# Annual Shrinkage Max-Sharpe Sector Portfolio, Hedged with the Index (`shrunk-mvo-sectors-shetty-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Mean -Variance Optimization of NSE Large Cap Portfolios-A Seven Cycle Out -of-Sample Test against Nifty 50 TRI (2019-2026) (Sumanth Shetty, 2026). https://doi.org/10.2139/ssrn.7682542
- Found by: ssrn (`doi:10.2139/ssrn.7682542`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core rule (annual long-only mean-variance optimisation with shrunk inputs over one large holding per sector) needs only daily prices. It can be tested on US sector ETFs, hedged against the market, as a loose proxy for the paper's NSE stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the optimiser with numpy only, for example projected gradient ascent on the Sharpe ratio. Project onto {sum w = 1, 0.01 <= w <= 0.25} by bisection on a shift followed by clipping. Start from equal weights, use a backtracking step size and a fixed iteration limit so results are deterministic. To test whether any feasible portfolio has a positive expected return, fill the weights greedily by highest mu (floor 0.01, cap 0.25). Daily (not annualised) inputs give the same optimal weights.

Ledoit-Wolf: with demeaned returns X (T x N), S = X'X/T, m = trace(S)/N, d2 = ||S - mI||_F^2, b2 = min(d2, (1/T^2) * sum_t ||x_t x_t' - S||_F^2), Sigma = (b2/d2) * mI + (1 - b2/d2) * S.

Decide 'formation month' from the date of the current call (month == 3). 'No position held' means the current positions are empty. Return no change rather than re-issuing weights in other months.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review shrunk-mvo-sectors-shetty-2026 --match yes` (or `--match no --note "..."`)
