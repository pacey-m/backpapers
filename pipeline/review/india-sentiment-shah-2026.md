# India VIX Sentiment Timing of Indian Equities (`india-sentiment-shah-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Investor Attention, Market Sentiment and Stock Return Predictability in the Indian Equity Market (Ankit Shah, Rakesh Panchal, 2026). https://doi.org/10.20944/preprints202612.2571.v1
- Found by: openalex (`doi:10.20944/preprints202612.2571.v1`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract proposes that investor sentiment and attention predict Indian equity returns, with very negative sentiment followed by losses. India VIX, one of the paper's named sentiment proxies, is a free daily series, so a loose monthly timing version can be tested on an India ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
India VIX is dated on NSE sessions and aligned to NYSE sessions; NSE closes before New York, so using the same date's value has no look-ahead. Group the non-missing ^INDIAVIX values by calendar month and take the last one in each month up to the decision date; do not forward-fill a month with no observation into the current month. Skip missing earlier months and use the last 24 available monthly values. Use numpy.quantile (or pandas quantile) with q = 2/3 and default linear interpolation. Return weights for INDA only, or with ^INDIAVIX at 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review india-sentiment-shah-2026 --match yes` (or `--match no --note "..."`)
