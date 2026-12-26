# Low-Minus-High Riskiness Stocks (Aumann-Serrano Measure) (`riskiness-bali-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A Generalized Measure of Riskiness (Turan G. Bali, Nusret Cakici, Fousseni Chabi-Yo, 2011). https://doi.org/10.1287/mnsc.1110.1373
- Found by: openalex (`doi:10.1287/mnsc.1110.1373`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The riskiness measure can also be computed from a stock's past return distribution, so a long-short cross-sectional sort on S&P 500 members is testable with daily prices. This is a loose proxy: the paper's main version uses option-implied distributions, and only the abstract was available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Let f(a) = mean(exp(-a*g)) - 1. f(0) = 0, f'(0) < 0 and f is convex, so there is exactly one positive root when min(g) < 0. Start with an upper bound of 1 and double it until f > 0, then bisect (about 60 iterations). Evaluate using log-mean-exp (subtract the maximum exponent) to avoid overflow, and test the sign of the log-mean-exp. If min(g) >= 0, set R = 0 (lowest riskiness). Do not forward-fill missing prices; skip stocks with any NaN in the last 273 closes. Break ties by ticker name so the result is deterministic. Vectorising the bisection across stocks is straightforward. If fewer than 50 stocks are eligible, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review riskiness-bali-2011 --match yes` (or `--match no --note "..."`)
