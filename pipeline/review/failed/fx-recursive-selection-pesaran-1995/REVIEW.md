# Recursive Model-Selection Timing on G10 Currencies (`fx-recursive-selection-pesaran-1995`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Predictability of Stock Returns: Robustness and Economic Significance (M. Hashem Pesaran, Allan Timmermann, 1995). https://doi.org/10.1111/j.1540-6261.1995.tb04055.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1995.tb04055.x#recursive-model-selection-timing-on-g10-currencies`); text used: abstract only (no open full text)
- One of several strategies in this paper: Recursive model-selection timing on G10 currencies: Monthly, for EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK, choose by adjusted R-squared among regressions of next month's return on the interest-rate difference and past 1, 3 and 12-month returns. Go long or short each pair by the sign of its forecast, in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The recursive model-selection forecast can be applied to nine G10 currency pairs using only daily rates and interest-rate differences. It differs from the main entry in market and predictors, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- The regression needs d(t) at past month-ends. Use the engine's history of rate differences if it exposes one.
- If only the decision-date value is readable, record it at every call, including any warm-up calls, keyed by date. While fewer than 15 usable rows contain d, drop d from the candidate set (8 models from r1, r3, r12, on all rows that have those three). Once there are at least 15, use all 16 models on the rows that have d.
- Never fill past d with today's value.
- Convert d to a decimal if the engine supplies it in percent.
- Use numpy.linalg.lstsq. If a design matrix is rank deficient (for example d constant over the window), skip that model.
- If the target's total sum of squares is zero, set the weight to 0.
- Drop incomplete months at the start of the window. The first month-end in the window may be a truncated month, but it is still that month's last close, so it is valid.
- A pair with missing data gets weight 0. The other weights stay at 1/9.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-recursive-selection-pesaran-1995 --match yes` (or `--match no --note "..."`)
