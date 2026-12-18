# Half-of-the-Month Effect in an Islamic Equity ETF (`half-month-islamic-etf-jebran-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Examining anomalies in Islamic equity market of Pakistan (Khalil Jebran, Shihua Chen, 2017). https://doi.org/10.1080/20430795.2017.1289455
- Found by: openalex (`doi:10.1080/20430795.2017.1289455`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes calendar anomalies (half-of-month, turn-of-month, day-of-week) that are implementable with daily closes. Pakistan's KMI-30 is not available, so a US-listed Shariah-compliant equity ETF is used as a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the calendar date of each session. Trade only on days when the target changes (day 16 -> exit, day 1 -> enter). If the 15th falls on a weekend, the last session on or before the 15th is the final long day, since the rule uses day-of-month <= 15 on each session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review half-month-islamic-etf-jebran-2017 --match yes` (or `--match no --note "..."`)
