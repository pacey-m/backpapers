# Currency Exposure to Relative Uncertainty (FX-Volatility Proxy) Long-Short (`epu-exposure-fx-proxy-fan-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Exposure, Not Level: Economic Policy Uncertainty and Currency Premia (Minyou Fan, Jiadong Liu, 2026). https://doi.org/10.2139/ssrn.7810979
- Found by: ssrn (`doi:10.2139/ssrn.7810979`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and the EPU data is not on Yahoo, so I implement a loose price-only proxy: sort G10 currencies by their beta to global FX-volatility shocks and go long the most adverse exposure against the least. This is a low-confidence test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly observations: sample U at every 5th weekday counting back from the decision date. dU is the difference of consecutive samples. Regress the same-period 5-day sum of log currency returns on dU with OLS (intercept included). If fewer than 60 observations are available, hold no positions. Break ties by pair name order. Forex carry is earned automatically by the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review epu-exposure-fx-proxy-fan-2026 --match yes` (or `--match no --note "..."`)
