# Ridge Forecast of 15-Minute Bitcoin Returns (`btc-ridge-15min-forecast-zeng-2026`)

- Outcome: **failed** on 2026-12-17 (AI-generated, unverified)
- Paper: Statistically Detectable, Economically Small: A Pre-Registered Out-of-Sample Test of Minute-Level Bitcoin Return Predictability (Gaoshan Zeng, 2026). https://doi.org/10.5281/zenodo.24330978
- Found by: openalex (`doi:10.5281/zenodo.24330978`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a ridge forecaster of 15-minute BTC returns built from causal 1-minute candle features, which can be approximated on Coinbase BTC-USD intraday bars. Details are missing, so this is a low-confidence implementation, and the paper itself says the edge is far below trading costs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Aggregate 1-minute bars to 15-minute bars aligned on UTC quarter-hours. Drop rows with NaN features/targets. Be careful about look-ahead: the last training target must end at or before the decision time. If history is insufficient, return the current weights unchanged or flat. Solve ridge in closed form with numpy; do not penalise the intercept.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-ridge-15min-forecast-zeng-2026 --match yes` (or `--match no --note "..."`)
