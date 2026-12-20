# Bollinger Band Mean Reversion on US Equity Index Futures (`bollinger-meanrev-us-index-futures-xiao-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Qualitative Comparison of Trend Following and Mean Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in Different Market State (肖丽恒, 2026). https://doi.org/10.61173/fe11342
- Found by: openalex (`doi:10.61173/fe11342#bollinger-mean-reversion-on-equity-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Bollinger mean reversion on equity index futures: Apply the 20-day, 2-sigma Bollinger entry with an SMA20 exit, long and short, to ES=F, NQ=F, RTY=F and YM=F, equal weight, daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a 20-day Bollinger Band mean-reversion rule that can be applied to equity index futures with daily settlement prices. It is distinct from the existing CSI 300 entry because it trades four US index futures, long and short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track each future's position state (long, short, flat) from the entry information. On the first decision all are flat. Use sample std (ddof=1). Skip an instrument if fewer than 20 closes are available. Use returns-based logic only on the back-adjusted series; bands are computed on the adjusted prices.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bollinger-meanrev-us-index-futures-xiao-2026 --match yes` (or `--match no --note "..."`)
