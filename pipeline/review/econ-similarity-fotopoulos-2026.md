# Factor Timing by Economic Similarity (Mean-Variance) (`econ-similarity-fotopoulos-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Mean Variance and Black-Litterman Portfolio Construction Based On Economic Similarity (Angelos Fotopoulos, 2026). https://doi.org/10.2139/ssrn.7808204
- Found by: ssrn (`doi:10.2139/ssrn.7808204`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, forecasting equity factor returns from economically similar past periods and holding a long-short mean-variance portfolio, can be approximated with factor ETFs and market-based indicators from daily prices. Only the abstract is available and the training history is much shorter than the paper's, so the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Use numpy's default_rng with a fixed seed (for example 0), re-created on every call (seeded from a constant plus the factor index), so results do not depend on call order.
- The forest must be written in numpy. With about 80 observations and 7 features, an exhaustive split search is cheap.
- T and s are positions in the price window. An observation needs s - 252 >= 0 (the correlation needs 252 daily returns, so 253 prices). The k = 0 target ends exactly at T, so there is no look-ahead.
- ^TNX and ^IRX are yields in percentage points; use simple differences.
- USO had a reverse split in 2020; adjusted closes handle it.
- Skip observations with any NaN indicator or target.
- Use np.linalg.solve for the weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review econ-similarity-fotopoulos-2026 --match yes` (or `--match no --note "..."`)
