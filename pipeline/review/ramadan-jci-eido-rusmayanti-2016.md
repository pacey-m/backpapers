# Ramadan Month Effect on Indonesian Equities (EIDO) (`ramadan-jci-eido-rusmayanti-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: PENGARUH BULAN RAMADHAN TERHADAP RETURN PASAR SAHAM DI BURSA EFEK INDONESIA (1425H-1434H) (Aprida Rusmayanti, Meina Wulansari Yusniar, Asrid Yuniar, 2016). https://doi.org/10.20527/jwm.v4i1.73
- Found by: openalex (`doi:10.20527/jwm.v4i1.73`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Ramadan calendar effect on the Indonesian stock market, which can be tested with a Jakarta-market ETF (EIDO) and hard-coded Ramadan dates. The paper itself finds no effect, so this tests whether one exists out of sample.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code the Ramadan date ranges as inclusive date intervals. Weight is 1.0 on EIDO if the decision date is within an interval, else 0. No leverage, no shorts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-jci-eido-rusmayanti-2016 --match yes` (or `--match no --note "..."`)
