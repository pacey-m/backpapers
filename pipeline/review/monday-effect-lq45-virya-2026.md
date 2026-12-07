# Indonesian Monday Effect: Skip Mondays in an Indonesia Equity ETF (`monday-effect-lq45-virya-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: MONDAY EFFECT ANOMALI TERHADAP INDEKS LQ45 DI BURSA EFEK INDONESIA PERIODE 2019-2024 (James Virya, 2026). https://doi.org/10.62237/jnm.v3i3.468
- Found by: openalex (`doi:10.62237/jnm.v3i3.468`); text used: open-access PDF (https://jurnal.publikacitramedia.com/index.php/jnm/article/download/468/369), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper tests a day-of-week anomaly: daily returns of Indonesia's LQ45 index are lower on Mondays. That signal needs only a calendar and daily closes. It can be traded with the US-listed iShares MSCI Indonesia ETF (EIDO), which has traded since 2010, by holding it on all days except over the Monday return.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: No strategy performance reported. Table 1 reports mean daily LQ45 returns of -0.174% (Monday), 0.108% (Tuesday), -0.011% (Wednesday), 0.014% (Thursday) and 0.039% (Friday) over 2019-2024.

## Notes from extraction to coding
Use the pandas weekday of the decision date: Thursday (weekday()==3) -> {'EIDO': 0.0}; all other weekdays -> {'EIDO': 1.0}. Returning the same target on consecutive days produces no trades; a 'no change' return on non-Thursday/non-Friday days is equivalent once the position is already full. On the first decision date, simply return the weekday-based target. No lookback is needed, so the backtest can start at the first available date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-effect-lq45-virya-2026 --match yes` (or `--match no --note "..."`)
