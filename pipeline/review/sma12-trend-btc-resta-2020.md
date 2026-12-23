# Bitcoin 12-Day Moving Average Crossover (Long/Short) (`sma12-trend-btc-resta-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Technical Analysis on the Bitcoin Market: Trading Opportunities or Investors’ Pitfall? (Marina R. Resta, Paolo Pagnottoni, Maria Elena De Giuli, 2020). https://doi.org/10.3390/risks8020044
- Found by: openalex (`doi:10.3390/risks8020044`); text used: open-access PDF (https://www.mdpi.com/2227-9091/8/2/44/pdf?version=1588764710), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's best daily rule is a 12-day moving-average price crossover on Bitcoin, going long or short, and this can be computed directly from BTC-USD daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hold the previous weight when the close equals the SMA. The first decision needs 12 closes. Weights are +1 or -1 only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma12-trend-btc-resta-2020 --match yes` (or `--match no --note "..."`)
