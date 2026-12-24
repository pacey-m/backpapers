# Pre-Islamic-Holiday Window in Indonesian Equities (EIDO) (`islamic-holiday-preholiday-eido-sandi-2015`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: ANALISIS ANOMALI HOLIDAY EFFECTTERHADAPRETURNSAHAM SYARIAH DI JAKARTA ISLAMIC INDEX (JII) PERIODE 2012-2014 (deni dwi sandi, 2015). https://doi.org/10.29300/aij.v1i1.765
- Found by: openalex (`doi:10.29300/aij.v1i1.765`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar effect (returns around Islamic holidays on Indonesian Islamic stocks) that can be traded with a daily Indonesia ETF and a hardcoded holiday date list. The paper itself finds mostly no effect, so this is a loose, low-confidence test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hardcoded holiday dates. Eid al-Fitr: 2018-06-15, 2019-06-05, 2020-05-24, 2021-05-13, 2022-05-02, 2023-04-22, 2024-04-10, 2025-03-31, 2026-03-20. Eid al-Adha: 2018-08-22, 2019-08-11, 2020-07-31, 2021-07-20, 2022-07-10, 2023-06-29, 2024-06-17, 2025-06-06, 2026-05-27. Islamic New Year: 2017-09-21, 2018-09-11, 2019-09-01, 2020-08-20, 2021-08-10, 2022-07-30, 2023-07-19, 2024-07-07, 2025-06-27, 2026-06-16. Also include 2017 Eid al-Fitr 2017-06-25 and Eid al-Adha 2017-09-01. If the holiday falls on a weekend, the last session before it is still the preceding trading day. Dates beyond the history window are simply ignored.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review islamic-holiday-preholiday-eido-sandi-2015 --match yes` (or `--match no --note "..."`)
