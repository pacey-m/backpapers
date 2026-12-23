# Recession-Proxy Short on US Equity Index Futures (`recession-proxy-short-index-futures-cram-2021`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Late to Recessions: Stocks and the Business Cycle (Roberto Gómez Cram, 2021). https://doi.org/10.1111/jofi.13100
- Found by: openalex (`doi:10.1111/jofi.13100#recession-proxy-equity-futures-trend`); text used: abstract only (no open full text)
- One of several strategies in this paper: Recession-proxy equity futures trend: On ES=F, NQ=F, RTY=F and YM=F: if SPY-style proxy (index below 200d SMA and negative 126d return) is ON, go short each index future with weight -0.25; otherwise stay flat. Monthly rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's finding that returns are negative in the months after a recession begins can be approximated with a price-based recession proxy (index below its 200-day average and negative 126-day return) that shorts US equity index futures. This is distinct from the main entry's signal and from a long-only version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end decision dates. Back-adjusted prices are fine for SMA and returns; compare the ES=F close to its SMA of the last 200 sessions including the current one. Return 0 weights if fewer than 200 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review recession-proxy-short-index-futures-cram-2021 --match yes` (or `--match no --note "..."`)
