# Ramadan Low-Volatility Long Malaysia (EWM) (`ramadan-lowvol-ewm-aqil-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: IMPACT OF ISLAMIC CALENDAR ANOMALIES ON STOCK RETURN: A COMPARATIVE STUDY OF SELECTED COUNTRIES (2000-2026) (Muhammad Aqil, Muhammad Asad Ali, Ibrar Ali Memon, 2026). https://doi.org/10.68156/qypqaf33
- Found by: openalex (`doi:10.68156/qypqaf33#ramadan-low-volatility-long-malaysia`); text used: abstract only (no open full text)
- One of several strategies in this paper: Ramadan low-volatility long Malaysia: Long EWM during the whole of Ramadan (Hijri month 9) and in cash otherwise, based on the paper's finding that Ramadan lowers FBM KLCI volatility. Daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's finding that Ramadan lowers FBM KLCI volatility can be turned into a calendar rule: hold the Malaysia ETF (EWM) during Ramadan and stay in cash otherwise. It needs only EWM daily closes and a hardcoded Ramadan date table.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hardcode the Ramadan start dates as pandas Timestamps and test membership with start <= date <= start + 29 days. Return weight 1.0 for EWM inside a window and 0.0 outside. No data is needed beyond EWM's own prices and the date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ramadan-lowvol-ewm-aqil-2026 --match yes` (or `--match no --note "..."`)
