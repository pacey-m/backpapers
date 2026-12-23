# VIX vs Model Volatility Forecast Mean Reversion in VXX (`vix-forecast-band-vxx-stroud-2014`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Bayesian Modeling and Forecasting of 24-Hour High-Frequency Volatility (Jonathan Stroud, Michael Slater Johannes, 2014). https://doi.org/10.1080/01621459.2014.937003
- Found by: openalex (`doi:10.1080/01621459.2014.937003`); text used: open-access PDF (https://arxiv.org/pdf/1211.2961), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core model (5-minute Bayesian stochastic volatility) cannot be run on daily data. Its trading application, mean reversion in VXX when VIX is far from the model's volatility forecast, can be approximated with daily SPY returns, ^VIX and VXX.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
VXX history may begin around 2009; make sure ^VIX, SPY and VXX are aligned and drop NaNs. Warm-up needs ~500 sessions of ratio r, so use all available history (up to ~700 sessions) and wait until at least 250 ratio values exist before trading. Track the current position state to apply the 'no change' logic. ^VIX weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-forecast-band-vxx-stroud-2014 --match yes` (or `--match no --note "..."`)
