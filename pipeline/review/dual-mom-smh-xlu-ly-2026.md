# Dual Momentum Between Semiconductors and Utilities with Gold/Cash Fallback (`dual-mom-smh-xlu-ly-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Dual Momentum in Equity-utility Portfolios: Empirical Performance, Risk-adjusted Returns, and Volatility Dynamics (Quang Thanh Ly, 2026). https://doi.org/10.2139/ssrn.7697362
- Found by: ssrn (`doi:10.2139/ssrn.7697362`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a dual-momentum rule on four liquid ETFs (SMH, XLU, BIL, GLD) that needs only monthly prices. It is directly implementable, though the exact absolute-momentum fallback logic has to be assumed from the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes: resample the daily closes to the last available session of each month and compare the latest month-end with the one 12 months earlier, which needs about 13 month-ends of history. If fewer than 13 month-ends are available, return no position (all weights 0) until enough history exists. With about 700 sessions of history, the lookback fits easily.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dual-mom-smh-xlu-ly-2026 --match yes` (or `--match no --note "..."`)
