# IPO ETF vs S&P 500 Spread by Daylight Season (`ipo-photoperiod-spread-kliger-2012`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: When chronobiology met economics: Seasonal affective disorder and the demand for initial public offerings. (Doron Kliger, Gregory Gurevich, Abraham Haim, 2012). https://doi.org/10.1037/a0029473
- Found by: openalex (`doi:10.1037/a0029473`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's IPO-level data (first-day returns by issue date) is not available, but its photoperiod mood effect on IPO demand can be proxied with a seasonal long/short spread between an IPO ETF and the S&P 500. Only the abstract was available, so the test is a loose, low-confidence proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision on the last NYSE session of the month; the target season is determined by the calendar month following the decision date (decision on 31 Dec uses January -> long IPO / short SPY). Before IPO has price history, return no positions. Weights are +/-0.5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ipo-photoperiod-spread-kliger-2012 --match yes` (or `--match no --note "..."`)
