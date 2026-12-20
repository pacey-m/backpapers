# Gold Autumn Seasonality (`gold-autumn-seasonal-bentes-2022`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: The impact of COVID-19 on gold seasonality (Sónia R. Bentes, Mariya Gubareva, Тамара Викторовна Теплова, 2022). https://doi.org/10.1080/00036846.2022.2033681
- Found by: openalex (`doi:10.1080/00036846.2022.2033681`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a gold 'autumn effect' (seasonally higher gold returns in fall). This can be tested as a calendar rule on gold futures or a gold ETF using daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision sets the weight for the next calendar month. Use the next month's number from the decision date's month (decision in August, September or October gives long). Otherwise flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gold-autumn-seasonal-bentes-2022 --match yes` (or `--match no --note "..."`)
