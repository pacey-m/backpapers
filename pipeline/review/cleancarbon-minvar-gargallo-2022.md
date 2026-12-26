# Minimum-Risk Energy, Clean Energy and Carbon Portfolio with ADCC-GARCH (`cleancarbon-minvar-gargallo-2022`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Dynamic risk management in European energy portfolios: Evolution of the role of clean and carbon markets (Pilar Gargallo, Luis Lample, Jesús Miguel, Manuel Salvador, 2022). https://doi.org/10.1016/j.egyr.2022.11.146
- Found by: openalex (`doi:10.1016/j.egyr.2022.11.146`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2352484722025306/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, a daily minimum-variance portfolio of dirty energy, clean energy and carbon using ADCC-GARCH covariances, needs only daily prices and can be tested with ETF proxies. Only the abstract was available, so the details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop dates where any of the three prices is missing before computing returns, and do not forward-fill KRBN from before its launch. Vectorise the grid searches over parameter combinations, looping only over time, to keep daily estimation fast. Break likelihood ties by the first combination in grid order. The positive-definite check can use np.linalg.eigvalsh with a minimum eigenvalue above 1e-10. Use only numpy (np.linalg is fine).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cleancarbon-minvar-gargallo-2022 --match yes` (or `--match no --note "..."`)
