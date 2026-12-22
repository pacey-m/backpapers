# Day-of-the-Week Long/Short on Saudi Arabia ETF (`weekday-ls-saudi-ksa-ulussever-2011`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Day-of-the-Week Effect in the Saudi Stock Exchange: A Non-Linear Garch Analysis (Talat Ulussever, İbrahim Güran Yumuşak, Musin Kar, 2011). https://doi.org/10.14706/jecoss11112
- Found by: openalex (`doi:10.14706/jecoss11112`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports a day-of-the-week effect in Saudi equities without giving the direction, so I implemented a long-weekday / short-Monday rule on the US-listed Saudi ETF KSA, with every choice documented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
KSA began trading in Sept 2015, so it has enough history. Use the decision date's weekday. Thursday -> -1, Fri/Mon/Tue/Wed -> +1. If the calendar skips a Thursday, treat the last session before a Friday execution as the short decision, i.e. the session whose next session is the last session of the week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-ls-saudi-ksa-ulussever-2011 --match yes` (or `--match no --note "..."`)
