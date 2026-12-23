# AI Equities Gated by High-Yield Credit Conditions (`ai-credit-gate-smh-krause-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The $3 Trillion Compute Gamble: Capital Intensity, Depreciation Cliffs and Expected Returns in the AI Infrastructure Cycle (David Krause, 2026). https://doi.org/10.2139/ssrn.7813078
- Found by: ssrn (`doi:10.2139/ssrn.7813078`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its one price-based testable idea is that widening high-yield credit spreads lower forward returns of AI-exposed equities, so I implemented a credit-spread-gated position in the semiconductor ETF SMH. The capex and accounting regressions need fundamentals data and cannot be tested.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use weekly decision dates on adjusted closes. Check the long-flat versus partial-short logic carefully. The 20-session change is ratio_t / ratio_{t-20} - 1. Weights for HYG and IEF must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ai-credit-gate-smh-krause-2026 --match yes` (or `--match no --note "..."`)
