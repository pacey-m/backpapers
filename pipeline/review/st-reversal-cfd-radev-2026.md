# Short-Term Reversal on a Multi-Asset CFD-Style Universe (`st-reversal-cfd-radev-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: What Survives at a Retail Broker? Four Published Trading Anomalies Re-tested on CFD Data with Spread, Commission and Overnight Financing (Vladimir Radev, 2026). https://doi.org/10.2139/ssrn.7772040
- Found by: ssrn (`doi:10.2139/ssrn.7772040`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. Only the abstract is available, but its surviving strategy, short-term reversal on a multi-asset set of index, commodity and currency CFDs, can be computed from daily closes of liquid ETF proxies. The unstated details are filled with standard choices and documented, and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the history up to and including the decision date. Compute volatility from simple daily returns over the last 60 sessions (61 closes needed). The 5-session return uses close[t] / close[t-5] - 1. Drop ETFs with NaN prices in the window from N. Apply the gross-exposure cap only if the sum of absolute weights exceeds 2. On the first decision, any ETF with insufficient history gets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review st-reversal-cfd-radev-2026 --match yes` (or `--match no --note "..."`)
