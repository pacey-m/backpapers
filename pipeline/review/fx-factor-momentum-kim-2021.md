# G10 Currency Style-Factor Momentum (`fx-factor-momentum-kim-2021`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Tactical factor allocation for multifactor portfolios (Saejoon Kim, 2021). https://doi.org/10.1080/13504851.2021.1893893
- Found by: openalex (`doi:10.1080/13504851.2021.1893893#g10-currency-style-factor-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 currency style-factor momentum: Build monthly long-short carry, 12-month momentum and 5-year-style reversal (limited to the available price window) portfolios from EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. Each month, hold equally only those factor portfolios whose own trailing 12-month return is positive.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's factor-momentum idea can be applied to carry, momentum and reversal portfolios built from daily G10 currency prices and interest-rate differences. It uses different markets and factors from the main equity entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end series: take the last row of each calendar month in the price history passed in; the decision date is month-end t. At least 31 month-ends (t-30 to t) are needed for reversal (s = t-12 needs s-18); about 650 sessions, within the 700 window. If fewer are available for a factor, treat that factor as not selected. Simple returns throughout. The rate difference the engine gives per pair is for being long the pair, so negate it for the USD_XXX pairs to get foreign minus US (check the engine's sign convention); it is an annual figure, expressed as a fraction, and is added once to the 12-month spot return. Keep the function stateless. Pairs with missing data on a date are excluded from that ranking; if fewer than 6 currencies are available, that factor is not selected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-factor-momentum-kim-2021 --match yes` (or `--match no --note "..."`)
