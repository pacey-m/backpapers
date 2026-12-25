# Stock Market Timing on Unexpected Volatility (`unexpected-volatility-zakamulin-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic Asset Allocation Strategies Basedon Unexpected Volatility (Valeriy Zakamulin, 2014). https://doi.org/10.3905/jai.2014.16.4.037
- Found by: openalex (`doi:10.3905/jai.2014.16.4.037`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is the surprise in stock market volatility, which can be computed from daily index-ETF closes alone. Only the abstract is available, so the volatility forecast model and the allocation rule are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group daily log returns by calendar month. Drop the earliest month in the window unless there is a close from the previous month before it, so that its first return exists. Use the last 30 complete months ending with the decision month. The regression residual for month t is in-sample (month t is one of the fitted pairs), which is intended. Guard against RV = 0 (not expected for SPY). BIL is traded only and is not used in the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review unexpected-volatility-zakamulin-2014 --match yes` (or `--match no --note "..."`)
