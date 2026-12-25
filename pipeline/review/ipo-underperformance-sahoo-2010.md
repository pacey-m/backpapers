# IPO Aftermarket Underperformance: Short Recent Listings, Long the Market (`ipo-underperformance-sahoo-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: After Market Pricing Performance of Initial Public Offerings (IPOs): Indian IPO Market 2002–2006 (Seshadev Sahoo, Prabina Rajib, 2010). https://doi.org/10.1177/0256090920100403
- Found by: openalex (`doi:10.1177/0256090920100403`); text used: abstract only (open-access PDF: HTTP 403 for https://journals.sagepub.com/doi/pdf/10.1177/0256090920100403)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's tradable claim is that shares bought after listing lag the market index, mainly in the first year. This can be loosely tested by shorting a US recent-IPO ETF against a market ETF, although the Indian IPO-level data itself is not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return fixed weights {SPY: 0.5, IPO: -0.5} at every month-end once both have a valid close. No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ipo-underperformance-sahoo-2010 --match yes` (or `--match no --note "..."`)
