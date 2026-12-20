# Thursday Day-of-the-Week Effect (Emerging Market Proxy) (`thursday-effect-eem-angelovska-2013`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: An Econometric Analysis of Market Anomaly - Day of the Week Effect on a Small Emerging Market (Julijana Angelovska, 2013). https://econpapers.repec.org/article/hurijaraf/v_3a3_3ay_3a2013_3ai_3a1_3ap_3a314-322.htm
- Found by: openalex (`title:an econometric analysis of market anomaly day of the week effect on a small emerging market`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a day-of-the-week effect (Thursday) that can be traded as a calendar rule. Macedonian stocks are not available, so the test uses an emerging-market ETF proxy, and the sign of the effect is assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights: +1.0 EEM when the decision date is a Tuesday, else 0. This yields a position held from Wednesday close to Thursday close. Handle holidays by checking that the next session is a Wednesday and the one after is a Thursday.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review thursday-effect-eem-angelovska-2013 --match yes` (or `--match no --note "..."`)
