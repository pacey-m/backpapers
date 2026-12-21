# Disease Outbreak Channel of Exchange Rate Predictability (`covid-outbreak-fx-forecast-iyke-2020`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: The Disease Outbreak Channel of Exchange Rate Return Predictability: Evidence from COVID-19 (Bernard Njindan Iyke, 2020). https://doi.org/10.1080/1540496x.2020.1784718
- Found by: openalex (`doi:10.1080/1540496x.2020.1784718`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The predictor is the national COVID-19 count of infections or deaths per million, an epidemiological series that no Yahoo price series carries. The test window from 2018 also has no outbreak data before 2020, so the signal cannot be built or tested.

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
      `python -m pipeline review covid-outbreak-fx-forecast-iyke-2020 --match yes` (or `--match no --note "..."`)
