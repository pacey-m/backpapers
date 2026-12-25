# Long-Run IPO Underperformance: Short New Listings, Long Small Caps (`ipo-underperformance-ritter-1991`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Long-Run Performance of Initial Public Offerings (Jay R. Ritter, 1991). https://doi.org/10.1111/j.1540-6261.1991.tb03743.x
- Found by: openalex (`doi:10.2307/2328687`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1540-6261.1991.tb03743.x)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The finding that newly listed firms lag comparable seasoned firms for about three years can be traded by shorting an ETF of recent US IPOs and buying a small-cap ETF, both with daily prices going back before 2016. It is a loose ETF proxy, because individual IPO dates and matched firms are not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
No lookback or warm-up is needed: the weights are constant whenever both closes on the decision date are finite. Return both weights as zero if either is missing. Do not use any later data or forward-fill a missing decision-date price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ipo-underperformance-ritter-1991 --match yes` (or `--match no --note "..."`)
