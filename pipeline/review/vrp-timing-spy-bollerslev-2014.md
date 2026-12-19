# Variance Risk Premium Timing of the S&P 500 (`vrp-timing-spy-bollerslev-2014`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Stock Return Predictability and Variance Risk Premia: Statistical Inference and International Evidence (Tim Bollerslev, James Marrone, Lai Xu, Hao Zhou, 2014). https://doi.org/10.1017/s0022109014000453
- Found by: openalex (`doi:10.1017/s0022109014000453`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says the variance risk premium (implied minus realized variance) predicts stock returns. A US version can be built from ^VIX and SPY daily closes, so it can be tested with free data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision; the trade executes at the next session close. Use log returns for the 21-day realized variance. Align SPY and ^VIX by date and drop days where either is missing. Median window is the last 500 VRP observations. Return weights {SPY: 1 or 0, ^VIX: 0}.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vrp-timing-spy-bollerslev-2014 --match yes` (or `--match no --note "..."`)
