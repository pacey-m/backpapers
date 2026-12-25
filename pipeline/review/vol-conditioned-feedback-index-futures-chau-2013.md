# Volatility-Conditioned Feedback Trading on US Equity Index Futures (`vol-conditioned-feedback-index-futures-chau-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: International Financial Reporting Standards and noise trading: Evidence from central and eastern European countries (Frankie Chau, Galiya B. Dosmukhambetova, Vasileios Kallinterakis, 2013). https://doi.org/10.1108/09675421311282531
- Found by: openalex (`doi:10.1108/09675421311282531#volatility-conditioned-feedback-on-equity-index-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://durham-repository.worktribe.com/file/1505090/1/Accepted%20Journal%20Article)
- One of several strategies in this paper: Volatility-conditioned feedback on equity index futures: Apply the same rule (continue the previous day's return when 20-day volatility is at or below its 250-day median, fade it otherwise) to ES=F, NQ=F and YM=F, equal-weighted, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes trend-chasing (feedback) trading whose strength depends on volatility. Applying a volatility-conditioned feedback rule to the three US equity index futures is testable with daily futures data. It is a distinct instrument set from the main entry's market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily returns of the back-adjusted series. Rolling vol20 series must be computed for the last 250 sessions, so about 270 sessions of history are needed. Sign function: zero return gives weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-conditioned-feedback-index-futures-chau-2013 --match yes` (or `--match no --note "..."`)
