# Saudi Equity Timing by Oil Market Volatility (`oilvol-saudi-alsubaiei-2023`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: How does oil market volatility impact mutual fund performance? (Bader Jawid Alsubaiei, Giovanni Calice, Andrew J. Vivian, 2023). https://doi.org/10.1016/j.iref.2023.08.023
- Found by: openalex (`doi:10.1016/j.iref.2023.08.023`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is a fund performance study, but its main finding (high oil volatility goes with weaker Saudi fund performance) implies a testable timing rule: hold Saudi equities only when oil volatility is low. It can be tested with daily ETF prices, though only as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group BNO daily returns by calendar month using only data up to the decision date; the decision date is the month's last session, so the current month is complete. Compute returns before grouping so that the first day of each month is included. Drop a first partial month in the history window (fewer than 15 returns). About 700 sessions of history is enough for 24 months. If KSA has no price on the decision date, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review oilvol-saudi-alsubaiei-2023 --match yes` (or `--match no --note "..."`)
