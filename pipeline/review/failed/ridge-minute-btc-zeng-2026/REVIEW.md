# Ridge 15-Minute Bitcoin Return Forecast (Sign Rule) (`ridge-minute-btc-zeng-2026`)

- Outcome: **failed** on 2026-12-24 (AI-generated, unverified)
- Paper: Statistically Detectable, Economically Small: A Pre-Registered Out-of-Sample Test of Minute-Level Bitcoin Return Predictability (Gaoshan Zeng, 2026). https://doi.org/10.5281/zenodo.24330978
- Found by: openalex (`doi:10.5281/zenodo.24330978`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a fixed Ridge forecast of 15-minute BTC returns from causal price/volume features on 1-minute candles. This can be approximated with Coinbase intraday BTC-USD bars, though the 14 features are unstated and must be assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Aggregate 1-minute bars to 15-minute bars aligned on UTC quarter hours. Use numpy closed-form ridge: (X'X + lambda*I_penalised)^-1 X'y. Only use training rows whose target end time is <= decision time. If history is too short return no change/flat. Keep the code fast: refit once per day and cache coefficients keyed by date.

## Validation
- Code attempts: 3 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 86400 1Min bars needs 41760 more bars before 2017-12-01 (intraday data starts 2017-12-01)
- Attempt 2 failed: data_coverage: lookback 44655 1Min bars needs 15 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ridge-minute-btc-zeng-2026 --match yes` (or `--match no --note "..."`)
