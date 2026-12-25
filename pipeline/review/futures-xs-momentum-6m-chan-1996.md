# Six-Month Cross-Sectional Momentum Across Futures Markets (`futures-xs-momentum-6m-chan-1996`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Momentum Strategies (Louis K.C. Chan, Narasimhan Jegadeesh, Josef Lakonishok, 1996). https://doi.org/10.1111/j.1540-6261.1996.tb05222.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1996.tb05222.x#six-month-cross-sectional-momentum-in-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Six-month cross-sectional momentum in futures: Each month, rank futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F) by their past six-month return. Go long the top third and short the bottom third, scaled to equal weights within each side.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The six-month cross-sectional momentum rule needs only daily futures prices. It applies the paper's stock signal to a different set of markets, so it is distinct from the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the history by taking the last non-NaN close in each calendar month, up to and including the decision date. The six-month return uses the latest month-end value and the one six calendar months before it (7 monthly observations). Treat a market as ineligible if either month has no data or if its latest close is stale (no price in the current month). Make sure the sum of absolute weights does not exceed 2 through floating-point rounding, for example by multiplying by 0.999999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-xs-momentum-6m-chan-1996 --match yes` (or `--match no --note "..."`)
