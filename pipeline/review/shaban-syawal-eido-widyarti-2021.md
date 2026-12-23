# Indonesia Sya'ban-Short / Syawal-Long Ramadan Calendar Rule (`shaban-syawal-eido-widyarti-2021`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Map of Changes in Abnormal Return and Trading Volume Activity: Reviewing the Effect of Ramadhan in Indonesia (Endang Tri Widyarti, Sugeng Wahyudi, Hersugondo Hersugondo, 2021). https://doi.org/10.13189/ujaf.2021.090519
- Found by: openalex (`doi:10.13189/ujaf.2021.090519`); text used: abstract only (open-access PDF: GET http://www.hrpub.org/download/20210930/UJAF19-12224622.pdf failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes an event study of Indonesian stocks around Ramadan, comparing the Sya'ban period before it with the Syawal period after it. This can be turned into a calendar rule on the EIDO ETF using hardcoded Hijri dates. The details are our assumptions, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 0 outside the windows. Windows are in calendar days, evaluated on the decision date. EIDO has traded since 2010, so no data issue. If the decision date is past the last hardcoded year, return 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review shaban-syawal-eido-widyarti-2021 --match yes` (or `--match no --note "..."`)
