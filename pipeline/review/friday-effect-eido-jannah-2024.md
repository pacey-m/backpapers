# Friday (Weekend Effect) Long in Indonesian Equities (`friday-effect-eido-jannah-2024`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Market Anomalies: January Effect and Weekend Effect on Stock Return (Rosidatul Jannah, Nur Kholis Hidayat, 2024). https://doi.org/10.34010/jika.v13i2.12783
- Found by: openalex (`doi:10.34010/jika.v13i2.12783`); text used: abstract only (open-access PDF: GET https://ojs.unikom.ac.id/index.php/jika/article/download/12783/4404 failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar rule (the weekend effect: positive Friday returns on Indonesian LQ45 stocks) that can be tested with daily closes of an Indonesia ETF. The January part is reported as negative, so the Friday rule is the tradable one.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday from the decision date: Wednesday decision -> weight 1; all other decision days -> 0. Handle holiday weeks by using the second-to-last session of the week as the entry decision and the third-to-last session... simply: enter at the close two sessions before the week's last session, exit at the week's last session close. Never trade the index tickers.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review friday-effect-eido-jannah-2024 --match yes` (or `--match no --note "..."`)
