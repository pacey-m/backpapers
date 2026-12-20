# Equity Risk Premium vs Term Premium Cycle Rotation (`erp-termpremium-cycle-kumar-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Bond and Stock Risk Premium Cycles: Implications for Asset Allocation (Pravesh Kumar, Alexander Rudin, 2026). https://doi.org/10.3905/jpm.2026.1.810
- Found by: openalex (`doi:10.3905/jpm.2026.1.810`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a regime rule that favours equities or duration depending on the relative move of the equity risk premium and the bond term premium. A price- and yield-based proxy (SPY return and the 10y-3m yield slope from Yahoo index tickers) can be traded as an SPY-versus-TLT long-short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If the ^TNX or ^IRX value is missing on a date, forward-fill it. The z-score history is the series of 126-day changes computed over the window provided. Return zero weights if fewer than 250 sessions are available. Output the weight for ^TNX and ^IRX as 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review erp-termpremium-cycle-kumar-2026 --match yes` (or `--match no --note "..."`)
