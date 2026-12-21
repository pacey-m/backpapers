# Cross-Asset Futures Cross-Sectional 12-1 Momentum (`xasset-futures-xs-mom-12-1-vayanos-2013`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: An Institutional Theory of Momentum and Reversal (Dimitri Vayanos, Paul Woolley, 2013). https://doi.org/10.1093/rfs/hht014
- Found by: openalex (`doi:10.1093/rfs/hht014#cross-asset-futures-momentum`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/system/files/working_papers/w14523/w14523.pdf)
- One of several strategies in this paper: Cross-asset futures momentum: Monthly cross-sectional 12-1 month return ranking across equity index, Treasury, commodity and currency futures. Long the top third and short the bottom third, equal-weighted.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's momentum prediction can be tested as a monthly cross-sectional 12-1 ranking across liquid CME futures in equity indices, Treasuries, commodities and currencies. It is a distinct long-short cross-asset rule, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use compounded daily returns to build the 12-1 signal (the ratio of cumulative growth at t-21 to growth at t-252), not raw price levels. Skip a future with NaN data in the window. If fewer than 6 futures are available, hold cash (all weights 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review xasset-futures-xs-mom-12-1-vayanos-2013 --match yes` (or `--match no --note "..."`)
