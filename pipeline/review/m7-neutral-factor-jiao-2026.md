# Concentration-Aware Factor Long-Short Without the Magnificent Seven (`m7-neutral-factor-jiao-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Factor Investing in the Age of the Magnificent Seven (Zixuan Jiao, 2026). https://doi.org/10.3905/jpm.2026.091
- Found by: openalex (`doi:10.3905/jpm.2026.091`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes factor portfolios in US large caps with concentration-aware handling of the Magnificent Seven, which can be tested with price-based factors on the S&P 500. Only the abstract is available, so the construction rests on our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Exclude the listed tickers by column name, ignoring any that are absent. Do not forward-fill missing prices for the eligibility test: require 253 non-null closes in the last 253 rows. Use pandas rank(pct=True), with momentum ascending and volatility descending so that low volatility gets a high rank. Break ties in the composite score deterministically by ticker name. Both GOOGL and GOOG are excluded. Each long weight is 0.5/K and each short weight is -0.5/K.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review m7-neutral-factor-jiao-2026 --match yes` (or `--match no --note "..."`)
