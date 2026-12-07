# Bitcoin Timing with a Yen-Yuan-Pound Dollar Trend Signal (`dollar-basket-btc-bossi-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Bitcoin: The Little Rule That Beats the Market (Manuel Amon Bossi, 2026). https://doi.org/10.5281/zenodo.24092036
- Found by: openalex (`doi:10.5281/zenodo.24092036`); text used: open-access PDF (https://zenodo.org/records/24092037/files/LittleRule_v1.1_20261109.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The core signal is a trend z-score of a yen, yuan and pound basket against the dollar, which can be built from free daily Yahoo FX quotes to time a Bitcoin position. A crypto universe cannot include FX signal tickers, so the test trades GBTC as the Bitcoin proxy and drops the power-law valuation tilt, which matches the paper's 'currency signal only' variant.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.313, annual return: 0.5906, annual vol: None
- Where: Table 3, row 'Currency signal only', full period 2014-01-01 to 2026-11-06, Bitcoin traded long/short with 10 bp cost and no financing. The main rule with the valuation tilt reports a Sharpe of 1.46 and a CAGR of 70.41%.

## Notes from extraction to coding
Signal tickers can have gaps or holidays that differ from NYSE sessions. Forward-fill them on the NYSE calendar and never trade them. CNY=X on Yahoo has occasional bad prints; leave them as they are (no outlier cleaning) so the result stays deterministic. Until all warm-up windows are filled (about 349 sessions for z, plus at least 30 z values for the scale), return weight 0 for GBTC. The scale s can be recomputed every session or only when the calendar quarter changes: the training cutoff is fixed within a quarter, so the result is the same. Chain-link the basket from whatever window start the engine provides. The z-scores do not depend on the starting level. If the window start falls mid-year, the reference r for that year is the window start.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dollar-basket-btc-bossi-2026 --match yes` (or `--match no --note "..."`)
