# Country Equity Momentum with a Trend Filter (`country-momentum-trend-apgwilym-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Price and Momentum as Robust Tactical Approaches to Global Equity Investing (Owain ap Gwilym, Andrew Clare, James Seaton, Stephen H. Thomas, 2010). https://doi.org/10.3905/joi.2010.19.3.080
- Found by: openalex (`doi:10.3905/joi.2010.19.3.080`); text used: abstract only (open-access PDF: HTTP 403 for https://joi.pm-research.com/content/iijinvest/19/3/80.full.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes country-index momentum winners with a trend-following filter, which can be tested with daily closes of liquid country ETFs. Only the abstract is available, so the parameters are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily history up to the decision date (last close in each calendar month). The 12-month return uses month-end values m[-1]/m[-13]-1; the average uses m[-10:]. Skip ETFs with any missing value among the 13 month-ends. If fewer than 8 are eligible, take all eligible ones as candidates but keep each weight at 1/8.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-momentum-trend-apgwilym-2010 --match yes` (or `--match no --note "..."`)
