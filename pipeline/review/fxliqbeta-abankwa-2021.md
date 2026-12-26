# FX Liquidity Risk Premium: Long-Short Currencies by Liquidity Beta (`fxliqbeta-abankwa-2021`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Measuring liquidity risk effects on carry trades across currencies and regimes (Samuel Abankwa, Lloyd P. Blenman, 2021). https://doi.org/10.1016/j.mulfin.2021.100683
- Found by: openalex (`doi:10.1016/j.mulfin.2021.100683`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1042444X21000074/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract says FX liquidity risk is priced across currencies, with safe havens having negative liquidity betas, so a long-short currency sort on liquidity beta can be tested with daily G10 rates. The liquidity measure must be proxied from daily closes and the details are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 526 rows of the price window. Drop any currency with a missing value in those rows from the ranking and from both cross-sectional averages (forward-filling isolated gaps first is fine). If fewer than 6 currencies remain, hold nothing. Break ties in beta by the instrument order in the list. Block returns are S[end]/S[start]-1, where start is the close just before the block's first daily return. Use numpy least squares for both regressions. Do not use the interest-rate differential in the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fxliqbeta-abankwa-2021 --match yes` (or `--match no --note "..."`)
