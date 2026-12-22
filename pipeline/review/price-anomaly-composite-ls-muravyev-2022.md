# Price-Based Anomaly Composite Long-Short in S&P 500 Stocks (`price-anomaly-composite-ls-muravyev-2022`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Anomalies and Their Short-Sale Costs (Dmitriy Muravyev, Neil D. Pearson, Joshua Matthew Pollet, 2022). https://doi.org/10.1111/jofi.13501
- Found by: openalex (`doi:10.1111/jofi.13501`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.13501)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes long-short portfolios built on many return anomalies, with returns concentrated in the short leg. A price-only composite of anomalies, long-short in point-in-time S&P 500 stocks, is the closest implementable test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop NaN stocks per signal before ranking. Equal-weight each leg over the number of selected names (at least 1 per leg). Use the last trading session of the month as the decision date. Return all-zero weights if fewer than 50 eligible stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-anomaly-composite-ls-muravyev-2022 --match yes` (or `--match no --note "..."`)
