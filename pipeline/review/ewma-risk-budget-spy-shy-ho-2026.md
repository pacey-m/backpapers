# Margin-Calibrated EWMA Risk-Budget Allocation between SPY and SHY (`ewma-risk-budget-spy-shy-ho-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: When Does Uncertainty Calibration Exhaust the Risk Budget? Mathematical Feasibility Analysis and a Convergence-Audited Neural–EWMA Comparison (Hien Ho, Jinho Cha, Han Sahng Min, Long K. Pham, Ho Thi Hoang Luong, 2026). https://doi.org/10.3390/ijfs14110327
- Found by: openalex (`doi:10.3390/ijfs14110327`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's EWMA variant is a weekly SPY/SHY allocation under a 12% annual volatility mandate. Estimated risk is inflated by an empirical uncertainty margin calibrated on past forecast errors, and all of this can be computed from daily prices. The neural model and the exact margin construction are not available from the abstract, so the test is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The roughly 700-session window allows about 128 blocks after the 60-session warm-up. Compute the EWMA covariance over the whole window on each call (deterministic). Build blocks backwards from the decision date: block k covers sessions [T-5k+1 ... T-5k+5] relative to the last observed session T, so the most recent block ends at T. The forecast for a block is the EWMA covariance at the session just before the block's first session. Skip blocks whose pre-block forecast index falls inside the 60-session warm-up. If the SPY variance forecast is zero or non-finite, skip that block. Use numpy.percentile with linear interpolation for the 90th percentile. Return weights {SPY: w, SHY: 1-w}. On the first decision, if fewer than 61 returns are available, hold 100% SHY.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ewma-risk-budget-spy-shy-ho-2026 --match yes` (or `--match no --note "..."`)
