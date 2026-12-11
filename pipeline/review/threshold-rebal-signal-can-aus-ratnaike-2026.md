# Local Threshold Rebalancing Signal in Canada and Australia (Equity-minus-Bond Timing) (`threshold-rebal-signal-can-aus-ratnaike-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Do Local Rebalancing Signals Predict Equity Returns? Evidence from Canada and Australia (Yasanji Ratnaike, 2026). https://doi.org/10.2139/ssrn.7771500
- Found by: ssrn (`doi:10.2139/ssrn.7771500`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The local Threshold rebalancing signal only needs daily closes of a domestic equity index and a domestic bond index, which Yahoo carries for Canada (TSX ETFs) and Australia (ASX ETFs). Only the abstract is available, so the signal construction and position sizing are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Forward-fill missing closes (local holidays) before computing returns, so a missing day gives a zero return. Start the 60/40 simulation on the first date in the window where both ETFs of a country have valid prices, and run it independently per country. Use the deviation from the decision date itself (after that day's drift, before any reset). If a country lacks enough history (fewer than about 20 valid sessions), set its weights to 0. Weights for the four tickers: equity = -0.5*s and bond = +0.5*s per country.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review threshold-rebal-signal-can-aus-ratnaike-2026 --match yes` (or `--match no --note "..."`)
