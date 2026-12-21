# Wednesday Effect in Indian Equities (INDA) (`wednesday-effect-india-etf-kumar-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Efficient Market Hypothesis and Calendar Effects: Empirical Evidences from the Indian Stock Markets (Harish Kumar, Rachna Jawa, 2017). https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID2981633_code2637921.pdf?abstractid=2981633&mirid=1&type=2
- Found by: openalex (`title:efficient market hypothesis and calendar effects empirical evidences from the indian stock markets`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a significant Wednesday effect and a December effect in NIFTY 50 returns. Both can be traded as calendar rules on an India ETF proxy (INDA) using daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 if the decision date's weekday is Monday or Tuesday, else 0. The first INDA data is 2012, so there is no warm-up issue.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review wednesday-effect-india-etf-kumar-2017 --match yes` (or `--match no --note "..."`)
