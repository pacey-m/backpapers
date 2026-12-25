# Long-Only Maximum-Sharpe Allocation Across Eight Futures Markets (`maxsharpe-futures-vuyyuru-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Empirical Evaluation of Portfolio Optimisation in US Technology Equities (Amulya Vuyyuru, 2026). https://doi.org/10.2139/ssrn.7808838
- Found by: ssrn (`doi:10.2139/ssrn.7808838#maximum-sharpe-allocation-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Maximum-Sharpe allocation across futures: Each month, set long-only weights that maximise the trailing 252-session Sharpe ratio across ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F and 6J=F, with gross exposure of 100%.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The maximum-Sharpe optimisation needs only trailing daily returns, which the futures data supply. Applied to eight futures across asset classes, it is distinct from the technology-stock main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the back-adjusted futures closes only through simple returns (pct_change). Drop rows with any NaN among the eight before taking the last 253. When subsets are scored, use np.linalg.solve and skip a subset if the matrix is singular. Iterate the subsets in a fixed order and replace the best only on a strictly higher score. Return explicit zero weights for unused markets. No annualisation is needed because it does not change the optimum.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review maxsharpe-futures-vuyyuru-2026 --match yes` (or `--match no --note "..."`)
