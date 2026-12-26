# Non-Price-Weighted vs Cap-Weighted Style Spread (`style-indices-hsu-2010`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: An Examination of Traditional Style Indices (Jason C. Hsu, Vitali mname Kalesnik, Himanshu Surti, 2010). https://doi.org/10.3905/jii.2010.1.2.014
- Found by: openalex (`doi:10.3905/jii.2010.1.2.014`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's idea, that non-price-weighted style portfolios are more efficient than cap-weighted style indices, can be tested as a long-short spread between US-listed ETFs using daily prices. Only the abstract is available, so the instruments and weights are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the fixed target weights on every month-end call, including the first. All four ETFs have history well before 2016, so no availability handling is needed beyond returning no position if any price is missing. Gross exposure is exactly 2.0, so do not let rounding push it above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review style-indices-hsu-2010 --match yes` (or `--match no --note "..."`)
