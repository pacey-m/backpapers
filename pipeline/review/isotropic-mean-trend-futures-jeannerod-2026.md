# Isotropic-Mean Trend Allocation on Futures (`isotropic-mean-trend-futures-jeannerod-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: On the Geometry of Signal-Driven Allocations: Between Mean-Variance and Isotropy (Louis Jeannerod, Maxime Lapides, Florent Segonne, 2026). https://arxiv.org/abs/2612.26674
- Found by: arxiv (`arxiv:2612.26674`); text used: arXiv HTML (https://arxiv.org/html/2612.26674)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is theoretical and makes no out-of-sample claim, but its Isotropic-Mean allocation can be applied to moving-average trend signals on a multi-asset futures universe, with the covariances estimated on a rolling window. The test is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align samples: for each t in the window, p_t uses returns up to and including t, paired with r_{t+1}. Use numpy eigh/svd. If the signal vector p_now is zero or any matrix is degenerate, return zero weights. The 10% volatility scaling uses Omega (daily) times 252.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review isotropic-mean-trend-futures-jeannerod-2026 --match yes` (or `--match no --note "..."`)
