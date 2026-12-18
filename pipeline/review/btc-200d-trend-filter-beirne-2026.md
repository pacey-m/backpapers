# Bitcoin 200-Day Trend Filter for Small Accounts (`btc-200d-trend-filter-beirne-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Trading Small: Efficient Systematic Strategies for Accounts under $5,000 (Ethan Beirne, 2026). https://doi.org/10.2139/ssrn.7797440
- Found by: ssrn (`doi:10.2139/ssrn.7797440`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names a concrete rule that survived out of sample: a 200-day trend filter on Bitcoin. It can be implemented with daily BTC-USD closes. Details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.79, annual return: None, annual vol: None
- Where: Abstract: annualized out-of-sample Sharpe 0.79 for the 200-day BTC trend filter vs 0.35 for buy-and-hold; max drawdown -33% vs -67%.

## Notes from extraction to coding
Need 200 days of history before the first signal. When the close is above the SMA200, the target weight is 1.0; otherwise it is 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-200d-trend-filter-beirne-2026 --match yes` (or `--match no --note "..."`)
