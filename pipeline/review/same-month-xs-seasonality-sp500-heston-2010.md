# Same-Calendar-Month Cross-Sectional Seasonality (S&P 500 Long-Short) (`same-month-xs-seasonality-sp500-heston-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Seasonality in the Cross Section of Stock Returns: The International Evidence (Steven L. Heston, Ronnie Sadka, 2010). https://doi.org/10.1017/s0022109010000451
- Found by: openalex (`doi:10.1017/s0022109010000451`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The same-calendar-month seasonality signal (stocks that outperformed in the same month in past years) can be computed from daily closes of S&P 500 members and traded as a monthly long-short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end price for a month = last available close in that month. Same-month lag-12 return means the return for the month one year before the target month, lag-24 two years before. With ~700 sessions of history, lag 24 may be partially available; use only complete occurrences. The target month is the month after the decision date's month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review same-month-xs-seasonality-sp500-heston-2010 --match yes` (or `--match no --note "..."`)
