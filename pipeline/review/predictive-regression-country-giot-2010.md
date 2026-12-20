# Country ETF Predictive Regression Timing (price-valuation proxy) (`predictive-regression-country-giot-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: On the statistical and economic performance of stock return predictive regression models: an international perspective (Pierre Giot, Mikael J. K. Petitjean, 2010). https://doi.org/10.1080/14697680903468971
- Found by: openalex (`doi:10.1080/14697680903468971`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes predictive regressions of country stock returns on valuation ratios and interest rates, which free price data cannot supply directly. A price-only proxy (price deviation from its trailing mean as the valuation signal) on country ETFs gives a testable rule, at low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log prices. Skip an ETF (zero weight) if there are fewer than about 100 usable regression observations. The regression uses only information up to the decision date (targets already realised). Cash is the remainder of NAV.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review predictive-regression-country-giot-2010 --match yes` (or `--match no --note "..."`)
