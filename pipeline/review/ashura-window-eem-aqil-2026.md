# Ashura Window Long on Emerging Markets (1-10 Muharram) (`ashura-window-eem-aqil-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: IMPACT OF ISLAMIC CALENDAR ANOMALIES ON STOCK RETURN: A COMPARATIVE STUDY OF SELECTED COUNTRIES (2000-2026) (Muhammad Aqil, Muhammad Asad Ali, Ibrar Ali Memon, 2026). https://doi.org/10.68156/qypqaf33
- Found by: openalex (`doi:10.68156/qypqaf33#ashura-window-long-on-emerging-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Ashura window long on emerging markets: Long EEM during 1-10 Muharram (tabular Hijri calendar) and in cash otherwise, as a proxy for the paper's KSE-100 Ashura effect. Daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Ashura (1-10 Muharram) calendar effect can be traded with a tabular Hijri calendar on a liquid emerging-market ETF proxy. The position is out of the market about 97% of the time, so returns differ from buy-and-hold.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the tabular Islamic calendar by converting the Gregorian date to a Julian Day Number, then to the Hijri year, month and day with the standard arithmetic algorithm: leap years are those where (11*year+14) mod 30 < 11, odd months have 30 days, even months have 29 days, and month 12 has 30 days in a leap year. Use the civil epoch JDN 1948440 (1 Muharram 1 AH = 16 July 622 Julian). Target weight is 1.0 on sessions with month == 1 and day <= 10, else 0. Use only numpy, pandas and math.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ashura-window-eem-aqil-2026 --match yes` (or `--match no --note "..."`)
