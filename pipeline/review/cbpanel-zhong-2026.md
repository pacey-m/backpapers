# Pooled Lagged-Return Forecasting of Convertible Bonds (`cbpanel-zhong-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Cross-Bond Panel Learning for Next-Day Price Forecasting of Chinese Convertible Bonds: A Reality Check (Derun Zhong, Guolian Wang, Shiqing Wang, Hongjie Feng, 2026). https://arxiv.org/abs/2610.33453
- Found by: arxiv (`arxiv:2610.33453`); text used: arXiv HTML (https://arxiv.org/html/2610.33453), references and proofs removed (3,374 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is a next-day forecasting test on Chinese convertible bonds, which free data cannot supply, but its signal (a regression pooled across bonds on lagged price changes) gives a tradable daily rule. It can be tested loosely on US-listed convertible bond ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 500 most recent target sessions available in the history passed in (fewer early on; FCVT and ICVT start in 2015, so early windows are shorter and FCVT contributes fewer rows). Forward-fill isolated missing closes before computing returns, but do not fill before a fund's first price. Use the population standard deviation; if a feature's standard deviation is zero, set that standardised feature to 0. Solve with numpy.linalg.solve. Return a full target weight vector every day, not 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cbpanel-zhong-2026 --match yes` (or `--match no --note "..."`)
