# Year-End Santa Claus Rally in S&P 500 Futures (`santa-claus-rally-es-rossi-2015`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The efficient market hypothesis and calendar anomalies: a literature review (Matteo Rossi, 2015). https://doi.org/10.1504/ijmfa.2015.074905
- Found by: openalex (`doi:10.1504/ijmfa.2015.074905`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is only a review of calendar anomalies, so I implemented one well-known effect it covers, the Santa Claus year-end rally, on S&P 500 futures. It is a daily-price rule with a clear signal that sits out of the market most of the year.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify the last sessions of December using the session dates in the data. If the date is after the final session of December in the history (the year is not yet complete), do not guess the window. Between the 2nd January session and the 6th-from-last December session of the same year, return 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review santa-claus-rally-es-rossi-2015 --match yes` (or `--match no --note "..."`)
