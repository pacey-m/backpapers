# Active QQQ Collar (Delta-Replicated) with Momentum and Volatility Signals (`qqq-active-collar-szado-2010`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Loosening Your Collar:Alternative Implementations of QQQ Collars (Edward Szado, Thomas Schneeweis, 2010). https://doi.org/10.3905/jot.2010.5.2.035
- Found by: openalex (`doi:10.3905/jot.2010.5.2.035`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The collar needs options, but its market exposure can be approximated by holding QQQ at the collar's Black-Scholes delta, with ^VXN as implied volatility. The momentum and volatility conditioning signals use only daily prices, so the idea can be tested as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find R as the first row in the history whose year and month equal those of the decision date. Recompute all R-based values from the history on every call (no stored state). Use adjusted closes for both S and S_R so their ratio is consistent. Forward-fill missing ^VXN values. Return zero weight if there are fewer than 252 ^VXN observations or 50 QQQ observations up to R, or if sigma is not positive. N(x) = 0.5 * (1 + math.erf(x / math.sqrt(2))). The standard deviation is the sample one (ddof=1).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review qqq-active-collar-szado-2010 --match yes` (or `--match no --note "..."`)
