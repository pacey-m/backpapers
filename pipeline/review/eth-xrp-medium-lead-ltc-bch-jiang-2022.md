# ETH/XRP Medium-Term Lead Signal Trading LTC/BCH (`eth-xrp-medium-lead-ltc-bch-jiang-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Is there any correlation between digital currency price fluctuation? Based on the DCC-GARCH and wavelet coherence analysis (Song Jiang, Jie Zhou, Shuang Qiu, 2022). https://doi.org/10.1080/1331677x.2022.2134901
- Found by: openalex (`doi:10.1080/1331677x.2022.2134901#eth-xrp-medium-term-lead`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/epdf/10.1080/1331677X.2022.2134901?needAccess=true&role=button)
- One of several strategies in this paper: ETH/XRP medium-term lead: Weekly: take the sign of the 20-day return of an equal-weight ETH-USD/XRP-USD pair and go long or short an equal-weight LTC-USD/BCH-USD basket accordingly, reflecting the paper's finding that ETH and XRP lead in the medium term.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says ETH and XRP lead the medium term. That gives a testable lead-lag rule: the sign of their 20-day return decides the direction held in LTC and BCH. It is a distinct signal and instrument set from the Bitcoin-led main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision on the last UTC day of each week. Needs 21 closes of ETH-USD and XRP-USD. If either leader or either follower has missing data on the decision date, return no change or zero weights. Never give the leaders a nonzero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review eth-xrp-medium-lead-ltc-bch-jiang-2022 --match yes` (or `--match no --note "..."`)
