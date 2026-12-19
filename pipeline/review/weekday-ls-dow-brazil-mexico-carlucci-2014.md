# Weekday Effect Long Friday / Short Monday on US, Brazil and Mexico Equity ETFs (`weekday-ls-dow-brazil-mexico-carlucci-2014`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: THE "WEEK-DAY EFFECT" ANOMALY IN THE BEHAVIOR OF STOCK INDEX RETURNS OF BRAZIL, MEXICO AND THE U.S.A. (Fábio Vogelaar Carlucci, Tabajara Pimenta Júnior, Fabiano Guasti Lima, Luiz Eduardo Gaio, 2014). http://www.businessjournalz.org/articlepdf/BMR-3437-July-2014-3(09)-d.pdf
- Found by: openalex (`title:the week day effect anomaly in the behavior of stock index returns of brazil mexico and the u s a`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper (abstract only) tests the day-of-the-week effect in the Dow Jones, Ibovespa and InMex and finds none. A tradable version is a Friday-long / Monday-short rule on US, Brazil and Mexico equity ETFs, which can be run on daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the weekday of the decision date. Wed -> +1/3 each; Thu -> -1/3 each; all other days -> 0. For holiday weeks, derive the long and short legs from the actual sessions: the long leg is the last session before the week's final session through that final session, and the short leg is that final session's close through the next session's close. Weekly turnover is roughly 2 units on a basket of weight 1, so costs matter.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-ls-dow-brazil-mexico-carlucci-2014 --match yes` (or `--match no --note "..."`)
