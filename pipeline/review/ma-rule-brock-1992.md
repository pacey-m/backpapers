# 200-Day Moving Average Rule on the Dow (Long-Short) (`ma-rule-brock-1992`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Simple Technical Trading Rules and the Stochastic Properties of Stock Returns (William Brock, Josef Lakonishok, Blake D. LeBaron, 1992). https://doi.org/10.1111/j.1540-6261.1992.tb04681.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1992.tb04681.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's moving-average and range-breakout rules need only daily closes of a stock index, which a Dow Jones ETF provides. The main entry is the long-short moving-average rule, matching the paper's comparison of buy and sell days.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The 200-day window includes today's close. Return the target weight (+1, -1 or 0) on every decision date, including an explicit 0 inside the band; do not carry the previous position. Drop missing values before taking the last 200 closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-rule-brock-1992 --match yes` (or `--match no --note "..."`)
