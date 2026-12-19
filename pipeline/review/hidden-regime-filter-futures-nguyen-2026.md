# Hidden-Regime Bayesian Trend Filter on Multi-Asset Futures (`hidden-regime-filter-futures-nguyen-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Exploratory Trend Following under a Hidden Regime Switching Model (Duy Nguyen, 2026). https://doi.org/10.2139/ssrn.7671642
- Found by: ssrn (`doi:10.2139/ssrn.7671642#hidden-regime-filter-trend-on-multi-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Hidden-regime filter trend on multi-asset futures: Apply the same two-state Bayesian drift filter with hysteresis thresholds to individual futures (ZN=F, GC=F, CL=F, 6E=F, ES=F), long or flat each at equal 1/5 weight, rebalanced daily, with drift and volatility scaled per market.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a two-state hidden-drift Bayesian filter with buy and sell thresholds, which can be built from daily closes. It is applied here to five liquid futures, long or flat.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the filter from scratch on each decision using the available history, so no state persists between calls. The result must be deterministic. If a market has fewer than 60 returns, hold it flat. Use log returns of the back-adjusted series; never use price levels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hidden-regime-filter-futures-nguyen-2026 --match yes` (or `--match no --note "..."`)
