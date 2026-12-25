# Government Bond Timing with Term Spread and Inverse Relative Wealth (`bond-timing-ilmanen-1995`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Time-Varying Expected Returns in International Bond Markets (Antti S. Ilmanen, 1995). https://doi.org/10.1111/j.1540-6261.1995.tb04792.x
- Found by: openalex (`doi:10.2307/2329416`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea of timing government bonds with a few global predictors can be approximated with daily Treasury yield indices, a world equity ETF and tradable bond ETFs. It is a loose proxy because only the abstract is available and the foreign yield and inflation data are not.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-ends by grouping the price window by calendar month and using the last non-missing value; the decision date is the current month-end. Forward-fill ^TNX, ^IRX and ACWI before sampling. Require 20 valid month-end spreads and 32 valid ACWI month-ends (20 inverse-relative-wealth values, each using the 12 preceding month-ends). If IEF or BNDX has no price on the decision date, give it weight 0 and leave the other at 0.5 times the position. Ties (value equal to its average) give -1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-timing-ilmanen-1995 --match yes` (or `--match no --note "..."`)
