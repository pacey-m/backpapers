# Volatility-Weighted Time-Series Momentum on Futures (`voltsmom-futures-duplessis-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Volatility Weighting Applied to Momentum Strategies (Johan du Plessis, Winfried George Hallerbach, 2016). https://doi.org/10.3905/jai.2017.19.3.040
- Found by: openalex (`doi:10.3905/jai.2017.19.3.040#volatility-scaled-time-series-momentum-on-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Volatility-scaled time-series momentum on futures: For equity index, Treasury, commodity and currency futures, go long or short each market by the sign of its 12-month return, with weight inversely proportional to its own 60-day volatility, scaled to a 10% per-market risk target; rebalance monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes volatility-weighted time-series momentum. It can be tested on CME futures using only daily returns, as a long/short rule on a different asset class from the industry-portfolio main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use returns computed from the back-adjusted futures series, not price levels. Skip a market if it has fewer than 253 sessions of history or its volatility is zero or NaN. Decide on the last session of each month. N counts only markets with valid data on that date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review voltsmom-futures-duplessis-2016 --match yes` (or `--match no --note "..."`)
