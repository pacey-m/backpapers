# December-January Seasonal Long in Thai Equities (`dec-jan-long-thailand-etf-friday-2015`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Seasonality in the Thai Stock Index (Haven Swint Friday, Nhieu Bo, 2015). https://doi.org/10.21102/gefj.2015.03.81.08
- Found by: openalex (`doi:10.21102/gefj.2015.03.81.08`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports significantly higher December and January returns in Thai equities, a calendar rule that can be tested with a Thailand ETF (THD) on a monthly rebalance. The Halloween effect is not significant in the paper, so the main entry is the December-January rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end decision date, check the calendar month of the decision date: weight 1.0 if it is 11 or 12, else 0. THD has traded since 2008, so there is no history problem.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dec-jan-long-thailand-etf-friday-2015 --match yes` (or `--match no --note "..."`)
