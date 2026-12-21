# S&P 500 with a Trend-Based Currency Hedge for a Non-USD Investor (`usd-trend-hedge-sp500-soberon-2026`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Protecting an S&P 500 Investment in the Currency You Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31 Currencies (Guillermo Soberón, 2026). https://doi.org/10.5281/zenodo.25406056
- Found by: openalex (`doi:10.5281/zenodo.25406056`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available and it gives no rules. The title implies a trend rule for hedging the dollar exposure of an S&P 500 holding, which can be implemented approximately with ES=F and currency futures.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use returns-based moving average on the back-adjusted 6E=F series (compare the price with its 200-session SMA; adjusted prices are fine for this). Warm-up requires 200 sessions. Weekly rebalance on the last session of each week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review usd-trend-hedge-sp500-soberon-2026 --match yes` (or `--match no --note "..."`)
