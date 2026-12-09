# Idiosyncratic (Residual) Momentum, 12-2 Months, S&P 500 Members (`imom-residual-eom-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Cross-Sectional Momentum and Idiosyncratic Momentum: Different Portfolios, Same Phenomenon (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7766358
- Found by: ssrn (`doi:10.2139/ssrn.7766358`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes idiosyncratic (residual) momentum next to classic total-return momentum over standard formation windows. Residual momentum can be computed from daily stock and market prices, so the rule is testable on point-in-time S&P 500 members, but only as a loose proxy of the Korean-market study.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Months are approximated in sessions: 252 sessions for the regression window and the 21 most recent sessions skipped. Regress on the full 252 sessions, then use only the residuals from positions 0..230 of the window (the oldest 231 sessions, ending 21 sessions before t) for the sum and the standard deviation (ddof=1). If fewer than 20 stocks are eligible, return all-zero weights. Before 252 sessions of history are available, return no positions. Vectorise the regressions: beta = cov(r_i, r_m) / var(r_m) and alpha = mean(r_i) - beta * mean(r_m), computed column by column on stocks with no NaNs in the window. Decile size = max(1, floor(N/10)). Break ties by ticker for determinism.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review imom-residual-eom-2026 --match yes` (or `--match no --note "..."`)
