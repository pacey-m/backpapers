# India Month-of-Year Seasonality (April and December Long) (`india-month-april-december-bansal-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Effect of Seasonality over Stock Exchanges in India (Ved Prakash Bansal, 2017). https://doi.org/10.48001/jbmis.2017.0401008
- Found by: openalex (`doi:10.48001/jbmis.2017.0401008`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports month-of-year seasonality in BSE 100 returns but gives no month list, so I implemented a fixed-month calendar rule on an India ETF and documented the month choice as an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
INDA has traded since 2012, so the full backtest is available. On the last session of March and of November, return weight 1.0 for INDA; on the last session of April and of December, return 0 (INDA is held through those month-ends). All other month-ends: 0 weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review india-month-april-december-bansal-2017 --match yes` (or `--match no --note "..."`)
