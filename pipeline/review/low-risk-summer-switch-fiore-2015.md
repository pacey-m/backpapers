# Low-Risk Stocks in Summer, High-Risk Stocks in Winter (`low-risk-summer-switch-fiore-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: A Tale of Two Anomalies: Higher Returns of Low‐Risk Stocks and Return Seasonality (Christopher Fiore, Atanu Saha, 2015). https://doi.org/10.1111/fire.12066
- Found by: openalex (`doi:10.1111/fire.12066`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a clear seasonal switch: hold low-risk stocks in summer (May-October) and the market (or high-risk) otherwise. This can be tested with S&P 500 stocks using price-only volatility sorting, long-short to differ from the market.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month of decision date d: holding month is d.month+1 (December wraps to January). Summer regime if the holding month is 5..10. Equal-weight within each leg; weights sum to zero net, 1.0 gross. Use pct_change over the last 126 sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review low-risk-summer-switch-fiore-2015 --match yes` (or `--match no --note "..."`)
