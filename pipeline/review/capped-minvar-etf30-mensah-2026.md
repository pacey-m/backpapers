# Turnover-Capped Minimum-Variance Portfolio of Multi-Asset ETFs (`capped-minvar-etf30-mensah-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Dynamic Scenario-Based Portfolio Optimization for Multi-Asset ETFs (Abigail A. Mensah, Ali M. Jaffri, Nicholas Appiah, W. Brent Lindquist, Svetlozar T. Rachev, Frank J. Fabozzi, 2026). https://arxiv.org/abs/2611.16540
- Found by: arxiv (`arxiv:2611.16540`); text used: arXiv HTML (https://arxiv.org/html/2611.16540)
- Model: claude-opus-5-5
- Decision: replicate. The paper's historical-input portfolios are daily-rebalanced optimizations computed only from a moving window of adjusted daily ETF closes. The long-only minimum-variance variant can be built with numpy, and almost all of its ETFs have enough Yahoo history.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.119, annual vol: 0.0857
- Where: Table 6, Historical LO MV: annualised geometric net return 11.90% (gross 11.95%), gross volatility 8.57%, over 21 Dec 2022 to 30 Sep 2026 (946 sessions). Table 1 reports only an unannualised daily Sharpe ratio (0.05216).

## Notes from extraction to coding
The strategy is path dependent: keep w_prev as instance state across calls. Initialise it to equal weight on the first call that has 505 valid closes for all 27 ETFs; before that, return equal weights. Drop any rows with missing prices across the 27 columns before taking the last 505 closes. For the projected gradient: run a fixed 500 iterations, step size 1/(largest eigenvalue of 2S), and use the standard sort-based Euclidean projection onto the simplex, so results are deterministic. Do not warm-start from earlier w_star values; warm-start from w_prev each day. After the capped step, clip tiny negatives (> -1e-12) to 0 and renormalise to sum 1 if needed. Never let tau exceed delta by more than numerical noise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review capped-minvar-etf30-mensah-2026 --match yes` (or `--match no --note "..."`)
