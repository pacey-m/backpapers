# Bitcoin 6-Hour Reversal (Negative Intraday Autocorrelation) (`btc-intraday-reversal-6h-catania-2019`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Bitcoin at High Frequency (Leopoldo Catania, Mads Sandholdt, 2019). https://doi.org/10.3390/jrfm12010036
- Found by: openalex (`doi:10.3390/jrfm12010036`); text used: open-access PDF (https://www.mdpi.com/1911-8074/12/1/36/pdf?version=1551325130), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly descriptive, but it documents negative first-order autocorrelation of Bitcoin returns at sampling intervals up to about 6 hours. That gives a testable intraday reversal rule on BTC-USD, which the engine's intraday crypto data can run.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
First decision: if there is no previous decision price, hold no position. Use the close of the 60-minute bar ending at each decision time. Consecutive decisions with the same sign need no trade, so only the sign changes generate turnover. The 'close' decision compares the 24:00 price with the 18:00 price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-intraday-reversal-6h-catania-2019 --match yes` (or `--match no --note "..."`)
