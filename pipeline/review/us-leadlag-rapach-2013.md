# US Lead-Lag in International Stock Markets (`us-leadlag-rapach-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: International Stock Return Predictability: What Is the Role of the United States? (David E. Rapach, Jack Strauss, Guofu Zhou, 2013). https://doi.org/10.1111/jofi.12041
- Found by: openalex (`doi:10.1111/jofi.12041`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal, last month's US stock return predicting next month's returns in other developed markets, needs only daily prices of SPY and country ETFs. Only the abstract is available, so the exact trading rule is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month of the history passed in; the decision date is the current month-end. Only the two most recent month-ends of SPY are needed. If a country ETF has no price on the decision date, give it weight 0 and leave the others at 10% each (do not rescale). SPY must be in the universe with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review us-leadlag-rapach-2013 --match yes` (or `--match no --note "..."`)
