# Interest Coverage and Market Value of Nigerian Industrial Goods Firms (`interest-coverage-value-andrew-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Financial Leverage and Market Value of Listed Industrial Goods Firms in Nigeria (Nsikak Ubong Andrew, Uwem Etim Uwah, 2026). https://doi.org/10.60787/ijcgd.vol1no2.135-146
- Found by: openalex (`doi:10.60787/ijcgd.vol1no2.135-146`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a panel-regression study of accounting leverage ratios (debt ratios, interest coverage) against market capitalisation for 11 Nigerian firms. It describes no trading strategy, and the data it uses (balance sheets, Nigerian Exchange fundamentals) cannot be replaced by free daily price series. Strictly it is closer to a reject, but a tradable idea (interest-coverage ranking) is only implied.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review interest-coverage-value-andrew-2026 --match yes` (or `--match no --note "..."`)
