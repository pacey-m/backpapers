# Sell in May and Go Away in Small-Cap Stocks (`sell-in-may-dzhabarov-2010`)

- Outcome: **published** on 2026-11-30 (AI-generated, unverified)
- Paper: Do Seasonal Anomalies Still Work? (Constantine Dzhabarov, William T. Ziemba, 2010). https://doi.org/10.3905/jpm.2010.36.3.093
- Found by: openalex (`doi:10.3905/jpm.2010.36.3.093`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper tests several calendar anomalies on Russell 2000 and S&P 500 futures, and each needs only dates and daily prices. The sell-in-May (Halloween) rule is the main strategy here, implemented on IWM from the abstract alone with standard assumptions; the other effects are listed separately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the calendar month of the rebalance date: month in {10, 11, 12, 1, 2, 3} gives weight 1.0 on IWM, otherwise 0.0. Always return an explicit weight for IWM, including 0.0, so the engine moves to cash. No price history or warm-up is needed, so the first decision in January 2018 is simply 'invested' (January is in the invested set). The strategy must not depend on the length of the history window. If the engine passes a rebalance date that is not the last session of a month, it should still work, because the rule depends only on the month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sell-in-may-dzhabarov-2010 --match yes` (or `--match no --note "..."`)
