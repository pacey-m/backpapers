# China-Risk Discount Spread: US-Listed Chinese Firms vs NASDAQ-100 (`china-discount-li-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: How Markets Price China Risk: Evidence from the Valuation Discount of US-Listed Chinese Firms (Li Li, Keming Liang, Bradford Cornell, 2026). https://doi.org/10.3905/joi.2026.021
- Found by: openalex (`doi:10.3905/joi.2026.021`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract reports a persistent valuation discount on US-listed Chinese firms and reads it as a priced China-risk premium. That can be tested with prices as a long Chinese-ADR, short NASDAQ-100 spread, although this is a loose proxy for a paper that studies valuation multiples rather than returns.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return {PGJ: 0.5, QQQ: -0.5} on every monthly call, including the first. No lookback is needed; if either price is missing on the decision date, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review china-discount-li-2026 --match yes` (or `--match no --note "..."`)
