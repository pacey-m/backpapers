# Business-Cycle Switch: Stock Picking in Booms, Market Timing in Recessions (`cycle-pick-timing-regime-kacperczyk-2014`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Time‐Varying Fund Manager Skill (Marcin T. Kacperczyk, Stijn Van Nieuwerburgh, Laura Veldkamp, 2014). https://doi.org/10.1111/jofi.12084
- Found by: openalex (`doi:10.1111/jofi.12084`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Manager skill and fund holdings are not observable from prices, but the abstract's core idea (stock picking in booms, market timing in recessions) can be turned into a price-based regime strategy. It uses S&P 500 cross-sectional selection in expansions and market timing in downturns.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes (last session of the month). Momentum = close[t-21]/close[t-252]-1. Quintiles are formed over valid names only. If fewer than 50 valid names, hold cash. The SPY 200-day MA needs 200 sessions of history; the 50-day MA is likewise computed on SPY closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cycle-pick-timing-regime-kacperczyk-2014 --match yes` (or `--match no --note "..."`)
