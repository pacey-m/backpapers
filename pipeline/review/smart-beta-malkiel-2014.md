# Equal-Weight Smart Beta versus the Cap-Weighted S&P 500 (`smart-beta-malkiel-2014`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Is Smart Beta Really Smart? (Burton Gordon Malkiel, 2014). https://doi.org/10.3905/jpm.2014.40.5.127
- Found by: openalex (`doi:10.3905/jpm.2014.40.5.127`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper assesses whether smart beta portfolios beat cap-weighted indexing on a risk-adjusted basis, which can be tested with liquid ETFs and daily prices. The abstract names no specific rule, so equal weighting, the most standard smart beta scheme, is assumed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return {RSP: 1.0, SPY: -1.0} on every month-end once both have a price. No lookback is needed. Gross exposure is exactly 2, which is at the limit, so do not exceed it through rounding.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review smart-beta-malkiel-2014 --match yes` (or `--match no --note "..."`)
