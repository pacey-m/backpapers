# Time-Series Momentum plus Turtle Breakouts with a Volatility-Dormancy Filter (`dormant-breakout-tsmom-krol-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583`); text used: open-access PDF (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The main strategy (12-month time-series momentum plus 55-day breakouts taken only after volatility compression) needs only daily prices. The paper mixes crypto and traditional assets, which the engine cannot do, so the main entry uses SPY, GLD and USO, and the crypto leg is listed as a separate strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.64, annual return: 0.087, annual vol: None
- Where: Table 1 / Table 3, 'M + TS portfolio' (momentum plus 55-day Turtle breakouts with the dormancy filter, five instruments including BTC and ETH, 1% risk per trade, after costs), 2000-2017 period. For 2018-2026 the paper reports Sharpe 1.03, CAGR 23.1% and max drawdown 14.1%.

## Notes from extraction to coding
Lookbacks: the momentum sleeve needs 253 closes; the breakout sleeve needs 56 closes for the 55-day extreme and 101 closes for N100. Before an instrument has enough history, set the affected sleeve to 0 for that instrument. If N20 is 0 or NaN, set that sleeve's weight to 0. Breakout state (direction, entry price, entry N20, entry weight) must be tracked per instrument. Either rebuild it from the engine's entry-date and entry-price information, or replay the deterministic rules over the available history window. The momentum weight is set at month-ends (the last session of each calendar month) and held between them; on the very first decision date, compute it immediately. Apply the cap of 2 on gross exposure after summing the two sleeves.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dormant-breakout-tsmom-krol-2026 --match yes` (or `--match no --note "..."`)
