# Concentrated Top-20 Momentum with Extreme-Winner Tilt (`concentrated-momentum-top20-pieper-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Riding the Amplifier: Concentrated Momentum in the Market's New Amplifier Regime (David A. Pieper, 2026). https://doi.org/10.2139/ssrn.7691199
- Found by: ssrn (`doi:10.2139/ssrn.7691199`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a concentrated ~20-name momentum vehicle for stocks with extreme 12-month returns; this can be tested with S&P 500 point-in-time members using daily prices, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 252 and 21 session offsets relative to the decision date. Drop stocks lacking a full window of prices. If fewer than 20 qualify, equal-weight the available ones at 5% each, remainder in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review concentrated-momentum-top20-pieper-2026 --match yes` (or `--match no --note "..."`)
