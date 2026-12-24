# Volatile-Minus-Stable (VMS) Idiosyncratic Volatility Factor (`vms-volatile-minus-stable-clarke-2010`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Know Your VMS Exposure (Roger Clarke, Harindra de Silva, Steven R. Thorley, 2010). https://doi.org/10.3905/jpm.2010.36.2.052
- Found by: openalex (`doi:10.3905/jpm.2010.36.2.052`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a volatile-minus-stable (VMS) idiosyncratic-volatility factor, which can be approximated as a long-short spread of S&P 500 stocks sorted on residual volatility computed from daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only members with a full 252-session history ending at the decision date; skip any with fewer than 200 valid returns. Residuals come from an OLS regression with an intercept. On the first decision date with enough history, build the portfolio normally. If fewer than 20 stocks qualify, hold the previous weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vms-volatile-minus-stable-clarke-2010 --match yes` (or `--match no --note "..."`)
