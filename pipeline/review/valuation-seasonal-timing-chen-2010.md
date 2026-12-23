# Valuation Seasonality Timing: Long Mid-December to Mid-July (`valuation-seasonal-timing-chen-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: A Valuation Study of Stock Market Seasonality and the Size Effect (Chen Zhiwu, Jan Jindra, 2010). https://doi.org/10.3905/jpm.2010.36.3.078
- Found by: openalex (`doi:10.3905/jpm.2010.36.3.078`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a seasonal valuation cycle (peak in mid-summer, trough in mid-December), which I turned into a calendar timing rule on the S&P 500. It is out of the market about 5 months a year.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 if (month==12 and day>=15) or month in 1..6 or (month==7 and day<=15), else 0. The decision on a date sets the target; execution happens at the next close, as in the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review valuation-seasonal-timing-chen-2010 --match yes` (or `--match no --note "..."`)
