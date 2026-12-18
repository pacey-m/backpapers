# January Effect: Russell 2000 minus S&P 500 Futures Spread (`january-small-minus-large-futures-dzhabarov-2010`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Do Seasonal Anomalies Still Work? (Constantine Dzhabarov, William T. Ziemba, 2010). https://doi.org/10.3905/jpm.2010.36.3.093
- Found by: openalex (`doi:10.3905/jpm.2010.36.3.093#january-effect-small-minus-large`); text used: abstract only (no open full text)
- One of several strategies in this paper: January effect (small minus large): Long Russell 2000 (small caps) and short S&P 500 (large caps) around the turn of the year, from mid-December through January, to capture small-cap outperformance in January; could be proxied with IWM vs SPY on daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The January small-minus-large effect can be tested as a long RTY=F / short ES=F calendar spread using futures, as the paper itself does. It is a distinct calendar spread, not a near-copy of the sell-in-May entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Window runs from 15 Dec of year Y to the last session of Jan of Y+1. Use calendar dates, not lookbacks. Weights +0.5 RTY, -0.5 ES inside the window; flat otherwise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-small-minus-large-futures-dzhabarov-2010 --match yes` (or `--match no --note "..."`)
