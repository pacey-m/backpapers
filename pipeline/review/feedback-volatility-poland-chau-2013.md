# Volatility-Conditioned Feedback Trading on Poland ETF (`feedback-volatility-poland-chau-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: International Financial Reporting Standards and noise trading: Evidence from central and eastern European countries (Frankie Chau, Galiya B. Dosmukhambetova, Vasileios Kallinterakis, 2013). https://doi.org/10.1108/09675421311282531
- Found by: openalex (`doi:10.1108/09675421311282531`); text used: abstract only (open-access PDF: HTTP 403 for https://durham-repository.worktribe.com/file/1505090/1/Accepted%20Journal%20Article)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an empirical test of Sentana-Wadhwani feedback trading, in which return autocorrelation depends on volatility. That can be turned into a tradable volatility-conditional continuation/reversal rule on a Poland ETF using daily prices. Implemented from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is +1, -1 or 0 on EPOL only. Use simple returns from adjusted closes. The volatility median is taken over the V series of the last 250 sessions; compute V as a rolling std of 20 returns, which needs about 270 sessions of history. Within the 700-session window this is fine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review feedback-volatility-poland-chau-2013 --match yes` (or `--match no --note "..."`)
