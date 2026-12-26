# Volatility Timing with an Equal-Weight HAR Forecast (`har-combination-clements-2024`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Forecast combination puzzle in the HAR model (Adam E. Clements, Andrey L. Vasnev, 2024). https://doi.org/10.1002/for.3029
- Found by: openalex (`doi:10.1002/for.3029`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, forecasting realized volatility with an equal-weight average of the daily, weekly and monthly HAR predictors and using it for volatility timing, can be computed from free intraday bars of liquid ETFs. Only the abstract is available, so the portfolio rule is our own standard choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Request at least 23 sessions of 5-minute bars so the first of the 22 sessions has an overnight return. At the close-1 decision, the 15:55-16:00 bar is not complete and must not be used for today. Early-close sessions simply have fewer bars. If a session has no bars for an ETF, skip it and take the last 22 sessions that have data; if today has no bars, return no change for that ETF. Overnight returns should use split- and dividend-adjusted prices; USO had a reverse split in 2020, which must not appear as a return. paper.year is set to 2024, the later candidate: the article appeared online in September 2023 and the journal issue is probably dated 2024.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review har-combination-clements-2024 --match yes` (or `--match no --note "..."`)
