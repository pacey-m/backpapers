# Crash-Day Low-Volatility Minus High-Volatility Spread (`crash-day-lowvol-spread-fauzi-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The effect of firm and stock characteristics on stock returns: Stock market crash analysis (Rizaldi Fauzi, Imam Wahyudi, 2016). https://doi.org/10.1016/j.jfds.2016.07.001
- Found by: openalex (`doi:10.1016/j.jfds.2016.07.001`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2405918816300204/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports that high-beta, high-volatility stocks lose more on crash days and that momentum persists during crashes, so I built a crash-triggered, dollar-neutral low-volatility-minus-high-volatility spread on S&P 500 stocks. This is a loose proxy of the paper's regressions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry date in state; hold 10 sessions after the decision date, then return zero weights. Return no-change on non-signal days while holding. Skip stocks with NaN in the 60-day window. Weight of SPY is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crash-day-lowvol-spread-fauzi-2016 --match yes` (or `--match no --note "..."`)
