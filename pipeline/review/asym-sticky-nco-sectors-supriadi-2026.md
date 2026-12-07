# Downside-Risk Nested Clustered Sector Allocation with a Sticky Regime Switch (`asym-sticky-nco-sectors-supriadi-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Mitigating Return Drag and Regime Whipsaws in Sector Rotation: An Asymmetric Downside-Aware Nested Clustered Optimization Framework (Supriadi, 2026). https://arxiv.org/abs/2611.05310
- Found by: arxiv (`arxiv:2611.05310`); text used: arXiv HTML (https://arxiv.org/html/2611.05310)
- Model: claude-opus-5-5
- Decision: replicate. The strategy needs only month-end prices of the S&P 500 sector ETFs, SPY, the VIX index and the 13-week T-bill yield, all available on Yahoo. The regime model (a two-state Gaussian HMM), the downside semi-covariance, the Ward clustering and the small simplex optimisations can all be written in numpy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.63, annual return: 0.1341, annual vol: 0.1771
- Where: Table I, 'Proposed Asym-Sticky-NCO' row, out-of-sample August 2020 to December 2025, 11 sector ETFs, gross of transaction costs; Sharpe is in excess of the 13-week T-bill yield.

## Notes from extraction to coding
Month-end series: take the last available close of each calendar month in the window, and treat the current decision date as the latest month-end. If fewer than 25 month-end prices (24 returns) are available for all sectors, return equal weights over the sectors that have data. Store the previous regime and the previous target weights on the strategy object between calls; if state is unavailable, start in Bull with equal-weight w_prev.

HMM: run the forward-backward pass in scaled form (normalise alpha at each step) to avoid underflow. If EM degenerates (a state with fewer than 2 effective observations), keep the previous regime.

Projected gradient: about 2000 iterations, step = 1 / (largest eigenvalue of the quadratic term + 1e-6), clipped to a reasonable range; use Euclidean projection onto the simplex (the sort-based algorithm); start from w_prev. In the Bull regime the linear return term (gamma = 1.2 on monthly means) dominates the small monthly semi-covariance, so solutions will often be concentrated in one sector per cluster. This is expected and must not be rescaled.

Ward clustering: implement with the Lance-Williams update on squared distances (or on the distances, as scipy does with a precomputed condensed matrix: scipy's 'ward' Lance-Williams update applied to the given distances). Cut at the 3-cluster level. Break ties by lowest index.

^IRX is in percent; forward-fill a missing ^IRX value, and use 0 if none is available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review asym-sticky-nco-sectors-supriadi-2026 --match yes` (or `--match no --note "..."`)
