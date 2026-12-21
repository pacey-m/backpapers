# Commodity Futures 12-Month Cross-Sectional Momentum (Long-Short Thirds) (`commodity-futures-12m-momentum-bartram-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Navigating the Factor Zoo Around the World: An Institutional Investor Perspective (Söhnke M. Bartram, Harald Lohre, Peter F. Pope, Ananthalakshmi Ranganathan, 2021). https://doi.org/10.1007/s11573-021-01035-y
- Found by: openalex (`doi:10.1007/s11573-021-01035-y#commodity-futures-momentum`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11573-021-01035-y.pdf), read in memory
- One of several strategies in this paper: Commodity futures momentum: Rank about 20 CME commodity futures on 12-month returns and go long the top third and short the bottom third, equal weight, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's commodity momentum factor (long the top third and short the bottom third of commodities on 12-month return, rebalanced monthly) can be built from CME commodity futures with daily back-adjusted prices. The signal and instruments differ from the paper's equity factors.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.1, annual return: 0.006, annual vol: 0.115
- Where: Fig. 3 (bar-chart values read in the extracted text), commodity momentum, GS macro momentum index RP15, Dec 2001-Jul 2020. The chart labels were read by position, so a person should check them.

## Notes from extraction to coding
Use month-end sessions, 252-session return from the continuous back-adjusted series. Skip markets with NaN at the decision date. With 20 markets, k=7 (round(6.67)). Weights are in fractions of NAV, long +0.5/k each, short -0.5/k each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-futures-12m-momentum-bartram-2021 --match yes` (or `--match no --note "..."`)
