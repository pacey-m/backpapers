# Worst-Case Correlation Long/Short Allocation in Gold and Crude Oil (`worstcase-corr-gold-oil-fouque-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Portfolio Optimization with Ambiguous Correlation and Stochastic Volatilities (Jean‐Pierre Fouque, Chi Seng Pun, Hoi Ying Wong, 2016). https://doi.org/10.1137/15m1032533
- Found by: openalex (`doi:10.1137/15m1032533#worst-case-correlation-allocation-gold-and-crude-oil`); text used: abstract only (no open full text)
- One of several strategies in this paper: Worst-case correlation allocation, gold and crude oil: The same worst-case-correlation long/short sizing rule, rebalanced monthly, applied to gold (GC=F) and WTI crude oil (CL=F) futures, giving exposure to commodity premiums and trends instead of stocks and bonds.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The worst-case-correlation sizing rule can be computed from daily futures returns for gold and WTI crude. It trades a different asset pair from the main entry, so its returns should differ; the unstated inputs are filled with documented standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe order is GC=F (gold) then CL=F (oil). Drop rows where either return is missing or non-finite before taking the trailing windows. The correlation windows are the 504 most recent values of a rolling(63).corr on the joint return series. The clipping of rho to +/-0.95 keeps 1 - rho*^2 away from zero. When r is inside the interval, set w_b exactly to 0 to avoid floating-point residue. Always return both weights on each month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review worstcase-corr-gold-oil-fouque-2016 --match yes` (or `--match no --note "..."`)
