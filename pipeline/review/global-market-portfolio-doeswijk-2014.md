# Global Multi-Asset Market Portfolio (`global-market-portfolio-doeswijk-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Global Multi-Asset Market Portfolio, 1959–2012 (Ronald Q. Doeswijk, Trevin Lam, Laurens A. P. Swinkels, 2014). https://doi.org/10.2469/faj.v70.n2.1
- Found by: openalex (`doi:10.2469/faj.v70.n2.1`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds a market-value-weighted portfolio of global asset classes, which can be held with liquid ETFs as a fixed-weight allocation. It has no trading signal and only the abstract is available, so the weights are our approximation.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the same weight dictionary on every monthly rebalance date, including the first one. No lookback is needed. All ETFs have traded since 2010 or earlier.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review global-market-portfolio-doeswijk-2014 --match yes` (or `--match no --note "..."`)
