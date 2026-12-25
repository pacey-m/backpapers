# US Equity Lead for Industrial Commodity Futures (`us-lead-commodities-rapach-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: International Stock Return Predictability: What Is the Role of the United States? (David E. Rapach, Jack Strauss, Guofu Zhou, 2013). https://doi.org/10.1111/jofi.12041
- Found by: openalex (`doi:10.1111/jofi.12041#us-equity-lead-for-industrial-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: US equity lead for industrial commodity futures: Apply the lead-lag signal to another asset class: at each month-end, go long an equal-weight basket of CL=F, HO=F, RB=F, HG=F and PA=F futures if ES=F rose over the past month, and short it if ES=F fell. ES=F is the signal only, and the basket is rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal (the sign of last month's S&P 500 futures return) and the traded markets are all available as CME futures. It differs from the main entry because it trades industrial commodities rather than non-US equities, although the commodity application is our own extension of the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available ES=F close in each calendar month within the history passed to the function; the decision date is the current month-end. Use prices only as ratios, since they are back-adjusted. Keep each market's weight at 0.2 in absolute value. If a basket market has no valid price on the decision date, give it weight 0 and do not redistribute. ES=F must be in the universe with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review us-lead-commodities-rapach-2013 --match yes` (or `--match no --note "..."`)
