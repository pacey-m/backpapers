# Variance-Regression Timing Across Eight Futures Markets (`svar-timing-futures-welch-2008`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Comprehensive Look at The Empirical Performance of Equity Premium Prediction (Ivo Welch, Amit Goyal, 2008). https://doi.org/10.1093/rfs/hhm014
- Found by: openalex (`doi:10.1093/rfs/hhm014#variance-regression-timing-across-futures`); text used: open-access PDF (https://repec.som.yale.edu/icfpub/publications/2412.pdf), read in memory, references and proofs removed (8,195 characters)
- One of several strategies in this paper: Variance-regression timing across futures: For each of a diversified set of futures (ES=F, ZN=F, CL=F, GC=F, ZC=F, LE=F, 6E=F, 6J=F), regress next month's return on that market's own realised variance from daily returns in the past month. Each month, go long if the forecast is above its historical mean and short if below, in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's stock-variance predictor needs only daily prices, so the same regression can be run separately on eight futures markets. It uses a volatility signal and a diversified long-short futures universe, as the requested variant specifies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each market independently after dropping its NaNs. Daily returns are P[d]/P[d-1]-1 on the full series; group them by (year, month). Month-end close is the last close in each month, and the monthly return is log(P_end/P_prev_end). Drop the first month group entirely from both variance and return observations, but use its last close as the base for the second month's return. With months 1..T usable, the pairs are (v[1], r[2]) ... (v[T-1], r[T]); the forecast uses v[T] and the benchmark is mean(r[2..T]). Skip the market (weight 0) if the pair count is below 24, var(x) is 0, or any needed value is non-finite (including a non-positive price ratio inside the log). The first decision in 2018 needs no special handling: the weights are computed directly from whatever history is in the window. Always return all eight weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review svar-timing-futures-welch-2008 --match yes` (or `--match no --note "..."`)
