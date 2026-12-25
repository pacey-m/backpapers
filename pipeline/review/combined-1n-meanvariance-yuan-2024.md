# 1/N Blended with Estimated Mean-Variance on Cross-Asset Futures (`combined-1n-meanvariance-yuan-2024`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Why Naive $ 1/N $ Diversification Is Not So Naive, and How to Beat It? (Ming Yuan, Guofu Zhou, 2024). https://doi.org/10.1017/s0022109023001175
- Found by: openalex (`doi:10.1017/s0022109023001175#1-n-combined-with-estimated-mean-variance-rule-multi-asset`); text used: abstract only (no open full text)
- One of several strategies in this paper: 1/N combined with estimated mean-variance rule (multi-asset): The paper's small-N case: each month, blend equal weights with mean-variance weights estimated from trailing returns, on a handful of futures across asset classes (ES=F, ZN=F, GC=F, CL=F, ZC=F, 6E=F, 6J=F). The estimated part can go long or short.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's small-N case (combining 1/N with an estimated mean-variance rule) needs only daily futures returns. Its long-short estimated leg on seven markets across asset classes can be tested directly, although only as a loose version built from the abstract.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns from consecutive prices without forward-filling across missing values, then drop rows with any NaN before taking the last 500. Use np.linalg.solve for inverse(S) * mu, and fall back to w_e on LinAlgError or non-finite results. All quantities are in daily units, so do not annualise. If pi1 + pi2 is not positive, set delta = 0. Every month returns a full set of target weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review combined-1n-meanvariance-yuan-2024 --match yes` (or `--match no --note "..."`)
