# Self-Momentum-Adjusted Rolling Mean-Variance on Sector ETFs (`self-momentum-adjusted-mv-han-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Self-Momentum: Portfolio Choice under Rolling Estimation (Chulwoo Han, 2026). https://doi.org/10.2139/ssrn.7736040
- Found by: ssrn (`doi:10.2139/ssrn.7736040`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper proposes portfolio rules estimated on rolling windows, plus a version adjusted for the serial correlation that re-estimation creates, and tests them on several asset datasets. Only the abstract is available, but a rolling plug-in mean-variance rule scaled down by its own estimated variance inflation can be built from daily ETF prices. Every detail below is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify month-ends inside the price window as the last session of each calendar month; the current decision date counts as a month-end. The current decision needs 252 returns plus 18 past month-ends, each with 252 returns before it and a following month: roughly 252 + 19*21 = 651 sessions, which fits in the ~700-session window. If fewer past month-ends qualify, use what is available (minimum 12, else VR = 1). Use the unbiased sample variance; compute autocovariance g_k as the mean of (x_i - xbar) * (x_{i-k} - xbar) over the available pairs, divided by n. If S_shrunk is singular, use the pseudo-inverse (numpy.linalg.pinv). Weights for all nine tickers must always be returned.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review self-momentum-adjusted-mv-han-2026 --match yes` (or `--match no --note "..."`)
