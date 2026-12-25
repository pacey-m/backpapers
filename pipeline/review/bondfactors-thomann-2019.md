# Four-Factor Composite Timing of Government Bonds (`bondfactors-thomann-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Factor-based tactical bond allocation and interest rate risk management (Andreas Thomann, 2019). https://doi.org/10.21314/jois.2019.112
- Found by: openalex (`doi:10.21314/jois.2019.112`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a tactical bond-versus-cash rule driven by an equal-weighted composite of four factors, which can be tested with Treasury futures and price-based factor proxies. The factors are not named, so they are our own standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights for all four tickers should be returned, with 0 for the signal-only ones. The futures prices are back-adjusted, so use them only in ratios. If a month-end price used in a ratio is missing or not positive, treat the inputs as unavailable and hold nothing. A roll yield of exactly 0 or a return of exactly 0 counts as not bullish for every factor. Use the latest available roll yield on or before the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bondfactors-thomann-2019 --match yes` (or `--match no --note "..."`)
