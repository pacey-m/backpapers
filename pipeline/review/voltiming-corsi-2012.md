# Volatility Timing of Stock and Treasury Bond Futures (`voltiming-corsi-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Realized Covariance Tick-by-Tick in Presence of Rounded Time Stamps and General Microstructure Effects (Fulvio Corsi, Francesco Audrino, 2012). https://doi.org/10.1093/jjfinec/nbs007
- Found by: openalex (`doi:10.1093/jjfinec/nbs007`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper evaluates its covariance estimators with a volatility-timing portfolio of S&P 500 and 30-year Treasury futures, which is a tradable rule. Daily settlement prices can stand in for the tick-based covariance, so the test is only a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop rows where either price is missing before computing returns. Use the most recent min(250, available) return pairs, with at least 100. If the covariance matrix is singular or mu' * inverse(S) * mu is not positive, return zero weights. Return new target weights on every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review voltiming-corsi-2012 --match yes` (or `--match no --note "..."`)
