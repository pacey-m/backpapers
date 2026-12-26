# Treasury Bond Timing from the Short Rate and Term Spread (`bond-rate-spread-timing-an-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Three Essays on Asset Pricing (Byeong-Je An, 2016). https://doi.org/10.7916/d8c82nv1
- Found by: openalex (`doi:10.7916/d8c82nv1#treasury-bond-timing-from-short-rate-and-term-spread`); text used: open-access PDF (https://academiccommons.columbia.edu/doi/10.7916/D87H1X4Q/download), read in memory, references and proofs removed (18,749 characters), cut to the first 200,000 of 246,529 characters
- One of several strategies in this paper: Treasury bond timing from short rate and term spread: At each month-end, forecast the monthly excess bond return as -0.0020 + 0.0340*short rate + 0.2653*term spread (the paper's bond regression). Go long IEF when the forecast is positive and short IEF when it is negative, with no stock position.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's bond return regression uses only the short rate and the term spread, which free Yahoo yield indices cover or closely approximate, so its sign can time IEF long or short. It is a bond-only yield-curve signal with no stock position, separate from the stock and bond allocation covered by the other entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The yield indices are in percent (for example 4.25 means 4.25%). Forward-fill missing yield values (bond market holidays, gaps) up to the decision date before taking the last value. If any of the three yields has no value yet, return zero weights. Very low or slightly negative ^IRX values are valid and should be used as they are. Universe order: IEF traded; the three indices always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-rate-spread-timing-an-2016 --match yes` (or `--match no --note "..."`)
