# US Stock Price Momentum, Winners minus Losers (`momentum-guerard-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Investing with Momentum: The Past, Present, and Future (John B. Guerard, Ganlin Xu, Mustafa N. Gultekin, 2012). https://doi.org/10.3905/joi.2012.21.1.068
- Found by: openalex (`doi:10.3905/joi.2012.21.1.068`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's claim that price momentum is rewarded in US stocks can be tested with daily prices of point-in-time S&P 500 members. The composite model with fundamentals and analyst revisions cannot, and is left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last non-missing close in each calendar month of the history. The current month counts as month t because decisions fall on its last session. Do not forward-fill a price across an entire missing month. Break ties in score deterministically by ticker name. If n is 0, or there are fewer than 13 month-ends of history, return all-zero weights. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example, scale by 0.999999 if needed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-guerard-2012 --match yes` (or `--match no --note "..."`)
