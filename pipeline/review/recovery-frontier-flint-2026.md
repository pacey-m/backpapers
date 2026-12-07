# Recovery Frontier Drawdown Exposure Rule (South African Equities) (`recovery-frontier-flint-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Understanding Drawdowns: Evidence, Models and Decision Rules (Emlyn Flint, Florence Chikurunhe, Luke van Schaik, 2026). https://doi.org/10.2139/ssrn.7685787
- Found by: ssrn (`doi:10.2139/ssrn.7685787`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a real-time decision rule: keep equity exposure while the probability of regaining the previous high within a set horizon, given current drawdown depth and Sharpe ratio, stays above an investor threshold, and cut exposure otherwise. That probability can be computed from daily prices alone using the closed-form first-passage probability of drifted Brownian motion. Only the abstract is available, so every parameter is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the standard normal CDF via math.erf: N(x) = 0.5*(1+erf(x/sqrt(2))). Guard against overflow in exp(2*mu*d/sigma^2): if mu > 0, the exponent can be large while the second N term is tiny, so compute the product in log space or clip the exponent (e.g. to 700). If sigma is zero or NaN, keep the previous position. The first decision needs at least 64 sessions of history; before that, hold no position. Clip P to [0,1]. d should be computed as max(0, ln(M/P_t)).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review recovery-frontier-flint-2026 --match yes` (or `--match no --note "..."`)
