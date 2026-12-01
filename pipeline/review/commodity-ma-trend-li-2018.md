# Moving-Average Trend Following on Commodity Futures (Chinese Markets Study, ETF Proxy) (`commodity-ma-trend-li-2018`)

- Outcome: **published** on 2026-12-01 (AI-generated, unverified)
- Paper: Do trend following strategies work in Chinese futures markets? (Bin Li, Di Zhang, Yang Zhou, 2018). https://doi.org/10.1002/fut.21856
- Found by: openalex (`doi:10.1002/fut.21856`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/fut.21856)
- Model: claude-opus-5-5
- Decision: replicate. The core signal is a moving-average trend rule on commodity futures prices, which can be computed from daily prices. Chinese futures have no free Yahoo data, so the rule is tested on US-listed commodity ETFs as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only each ETF's own non-NaN history. Require at least 50 valid closes before an ETF gets a nonzero signal. N counts only the ETFs that are eligible on the date, so the gross exposure stays at 1 when all signals are nonzero. On the first decision date, compute the signals from the available window. A ticker that is missing on a date gets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-ma-trend-li-2018 --match yes` (or `--match no --note "..."`)
