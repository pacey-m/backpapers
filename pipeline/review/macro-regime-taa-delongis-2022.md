# Macro Regime Tactical Asset Allocation (price-proxy version) (`macro-regime-taa-delongis-2022`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Tactical Asset Allocation, Risk Premia, and the Business Cycle: A Macro Regime Approach (Alessio de Longis, Dianne Ellis, 2022). https://doi.org/10.3905/jpm.2022.1.456
- Found by: openalex (`doi:10.3905/jpm.2022.1.456`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The paper's OECD leading-indicator and risk-appetite regimes are replaced by price-only proxies from ETFs, giving a testable regime-based multi-asset rotation. Confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 63-session lookbacks on daily adjusted closes at the last session of each month. Mean price of the sector groups is the simple average of the three ETF prices. Signal ETFs must have weight 0 unless listed in the regime weights (HYG and IEF are traded in some regimes). Cash is the unallocated remainder.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review macro-regime-taa-delongis-2022 --match yes` (or `--match no --note "..."`)
