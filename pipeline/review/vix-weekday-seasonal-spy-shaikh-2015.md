# Weekday Implied-Volatility Seasonality: Hold SPY Through the Mid-to-Late Week (`vix-weekday-seasonal-spy-shaikh-2015`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: On the relationship between implied volatility index and equity index returns (Imlak Shaikh, Puja Padhi, 2015). https://doi.org/10.1108/jes-12-2013-0198
- Found by: openalex (`doi:10.1108/jes-12-2013-0198`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its tradable content is the weekly pattern of implied volatility (VIX high at the week's open, lower on later days), which I turned into a calendar rule on SPY. The asymmetric VIX/return relation is descriptive and gives no separate rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight depends only on the weekday of the decision date (Mon/Tue/Wed = 1, Thu/Fri = 0). No VIX data is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-weekday-seasonal-spy-shaikh-2015 --match yes` (or `--match no --note "..."`)
