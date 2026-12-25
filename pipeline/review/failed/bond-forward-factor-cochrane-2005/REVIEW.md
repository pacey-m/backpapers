# Forward-Rate Factor Timing of Treasury Bonds (`bond-forward-factor-cochrane-2005`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Bond Risk Premia (John H. Cochrane, Monika Piazzesi, 2005). https://doi.org/10.1257/0002828053828581
- Found by: openalex (`doi:10.1257/0002828053828581`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/papers/w9178.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea, timing bonds with a tent-shaped combination of forward rates, can be roughly tested using Yahoo's Treasury yield indices as signals and Treasury ETFs as the traded assets. The exact 1-to-5-year forward curve is not available, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Yahoo quotes ^IRX, ^FVX and ^TNX directly in percent, so no rescaling is needed. These indices may have gaps on some bond-market holidays, so forward-fill before computing x. Compute the rolling 21-session average first, then take the trailing 504-value mean of that smoothed series, dropping NaNs. The price window holds about 700 sessions, which is enough. Return zero weights for the three index tickers.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-forward-factor-cochrane-2005 --match yes` (or `--match no --note "..."`)
