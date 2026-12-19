# Variance Risk Premium Proxy Timing of the S&P 500 (`structural-vrp-timing-shiraya-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Forecasting Realized Volatility from Option Prices: A Structural Approach (Kenichiro Shiraya, Tomohisa Yamakami, Akira Yamazaki, 2026). https://doi.org/10.1093/rof/rfag061
- Found by: openalex (`doi:10.1093/rof/rfag061`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says the structurally implied variance risk premium predicts excess returns and works as a signal for variance swap trading. A price-only proxy can be built from VIX and SPY realized variance, but only as a loose test of the paper's option-based, structural measure.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns of SPY for the realized variance. Compute the VRP series by rolling over the available history: the first VRP needs 22 SPY closes, and the percentile window needs 504 VRP values. The history is capped at about 700 sessions, so 504 plus 21 fits. Align VIX and SPY by date and drop days where either is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review structural-vrp-timing-shiraya-2026 --match yes` (or `--match no --note "..."`)
