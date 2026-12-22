# Short the November Dip in Emerging Markets (`november-short-eem-angelovska-2014`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Month Related Seasonality on the Macedonian Stock Market (Julijana Angelovska, 2014). http://www.berjournal.com/wp-content/plugins/downloads-manager/upload/BERJ%205(1)14%20Article%208.pdf
- Found by: openalex (`title:month related seasonality on the macedonian stock market`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's actionable finding is that November returns are significantly lower than other months. The Macedonian exchange is not tradable with free data, so I test the rule on an emerging-market ETF proxy (EEM).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
At the monthly decision on the last session of October return {EEM: -1.0}; at all other month-ends return {EEM: 0.0}.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review november-short-eem-angelovska-2014 --match yes` (or `--match no --note "..."`)
