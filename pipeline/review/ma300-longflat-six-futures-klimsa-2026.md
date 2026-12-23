# 300-Day Trend Rule on Six Futures Markets (Long-Flat) (`ma300-longflat-six-futures-klimsa-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Buying the Dip versus Holding and Trend Following: Evidence from the S&P 500, 1999-2026 (Jan Klimša, 2026). https://doi.org/10.2139/ssrn.7813878
- Found by: ssrn (`doi:10.2139/ssrn.7813878#300-day-trend-on-multi-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: 300-day trend on multi-asset futures: Long-flat (or long-short) 300-day moving-average rule applied separately to ES=F, ZN=F, GC=F, CL=F, 6E=F and ZC=F, equal risk weight, daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 300-day moving-average trend rule can be applied to six CME futures from daily prices. This entry is the multi-asset futures version, which differs from the main SPY dip-buying entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are computed on every daily call. To limit turnover, the weights may be recomputed daily without any threshold. If fewer than 301 sessions of history exist for any market, return all zeros. Use simple returns (close/close-1) for the volatility estimate.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma300-longflat-six-futures-klimsa-2026 --match yes` (or `--match no --note "..."`)
