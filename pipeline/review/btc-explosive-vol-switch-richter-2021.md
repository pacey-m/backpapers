# Bitcoin Explosive-Volatility Switch (variance-ratio proxy for GARCH change epochs) (`btc-explosive-vol-switch-richter-2021`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Testing for parameter change epochs in GARCH time series (Stefan Richter, Weining Wang, Wei Biao Wu, 2021). https://doi.org/10.1093/ectj/utad006
- Found by: openalex (`doi:10.1093/ectj/utad006#btc-explosive-volatility-switch`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/ectj/advance-article-pdf/doi/10.1093/ectj/utad006/49529042/utad006.pdf)
- One of several strategies in this paper: BTC explosive-volatility switch: Same variance-ratio detector (21-day against 250-day squared returns, enter at 2.0, exit at 1.25) on BTC-USD. Long BTC-USD in the normal state, flat in the abnormal state. Daily rebalancing on the crypto calendar.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes detecting abnormal volatility-parameter periods; a variance-ratio detector with hysteresis is a standard price-only proxy. Applied to BTC-USD with a long-or-flat rule, it is distinct from the main entry, which trades a different instrument.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hysteresis state must be recomputed from history each call (the function sees ~700 days): iterate through the last ~450 days of ratios from the first valid one, starting normal, to get the current state. Use simple mean of squared log returns; no demeaning.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-explosive-vol-switch-richter-2021 --match yes` (or `--match no --note "..."`)
