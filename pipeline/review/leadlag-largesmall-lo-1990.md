# Large-to-Small Weekly Lead-Lag Spread (`leadlag-largesmall-lo-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: When are Contrarian Profits Due to Stock Market Overreaction? (Andrew W. Lo, A. Craig MacKinlay, 1990). https://doi.org/10.3386/w2977
- Found by: openalex (`doi:10.3386/w2977#large-to-small-lead-lag`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w2977)
- One of several strategies in this paper: Large-to-small lead-lag: Weekly: go long small-cap ETF IWM and short SPY after a week in which SPY rose, and the reverse after a week in which it fell, based on the paper's finding that large-stock returns lead small-stock returns. Uses IWM and SPY with weekly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The large-to-small lead-lag effect can be tested with daily closes of SPY and IWM. It is a cross-asset continuation signal on a size spread, distinct from a cross-sectional contrarian strategy on individual stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take weekly closes from the daily history by grouping on the ISO (year, week) and keeping the last available close of each group. The signal is the last weekly close divided by the one before it, minus 1. The current group ends on the decision date. Holiday-shortened weeks count as normal weeks. Return the target weights at every weekly decision, not 'no change'. The two absolute weights sum to exactly 2.0, the engine's limit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review leadlag-largesmall-lo-1990 --match yes` (or `--match no --note "..."`)
