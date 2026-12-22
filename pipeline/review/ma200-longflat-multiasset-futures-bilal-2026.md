# 200-Day MA Long-or-Flat Trend on Six Futures Markets (`ma200-longflat-multiasset-futures-bilal-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Risk, Return and Volatility Regimes in Goldman Sachs Stock, 1999–2026: A Visual Exploratory Analysis (Sareena Bilal, 2026). https://doi.org/10.6084/m9.figshare.35443747
- Found by: openalex (`doi:10.6084/m9.figshare.35443747#200-day-ma-trend-on-multi-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: 200-day MA trend on multi-asset futures: Long-or-flat rule on each of ES=F, ZN=F, GC=F, CL=F, 6E=F and ZC=F: hold +1/6 notional per market when its close is above its 200-day SMA, otherwise 0. Daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a 200-day moving-average rule; applied to a six-market futures basket it is a distinct, implementable multi-asset trend strategy, different from the main single-stock GS entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 200 sessions of history per market before signalling; treat missing history as flat. Use the back-adjusted close series only for the ratio close/SMA. Weights are 1/6 per market regardless of how many are active.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma200-longflat-multiasset-futures-bilal-2026 --match yes` (or `--match no --note "..."`)
