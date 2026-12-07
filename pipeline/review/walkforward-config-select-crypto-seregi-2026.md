# Weekly Walk-Forward Selection of BTC/ETH Trend Configurations (`walkforward-config-select-crypto-seregi-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Alpha Sentient: Walk-Forward Cryptocurrency Backtesting and Negative Strategy Results (2024-2026) (Tomi Seregi, 2026). https://doi.org/10.2139/ssrn.7747878
- Found by: ssrn (`doi:10.2139/ssrn.7747878`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a testable idea: each week, pick the BTC/ETH rule configurations with the best trailing 30-day net performance and combine up to three of them for the next week. This needs only daily crypto prices. The paper withholds its 24 configurations and parameters, so we build our own standard grid of trend and momentum rules and mark confidence as low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the full simulation of all 24 configurations from the available price window on each call, so the code stays deterministic and stateless. To find the selected set, take the most recent week-end session up to and including today and rank configurations using data up to that date only. Warm-up needs 100 days for the longest lookback, plus 2 days for the lagged positions, plus 30 days of returns. Since ETH-USD starts on 2017-11-09, the first selection will fall in about March 2018. Positions use today's close for the signal and the engine fills at the next close, which matches the simulated pos_{t-1} convention. In the simulation, pos_{t-2} for the first simulated day can be taken as 0. On the moving-average rule, use strict '>' for long. The 30-day window counts calendar days, which are sessions on the crypto calendar.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review walkforward-config-select-crypto-seregi-2026 --match yes` (or `--match no --note "..."`)
