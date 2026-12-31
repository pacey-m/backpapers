# European Size Premium: Small Caps Minus Large Caps (`europe-country-momentum-ls-bauer-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Conditional Asset Pricing and Stock Market Anomalies in Europe (Rob M. M. J. Bauer, Mathijs Cosemans, Peter C. Schotman, 2010). https://doi.org/10.1111/j.1468-036x.2008.00453.x
- Found by: openalex (`doi:10.1111/j.1468-036x.2008.00453.x`); text used: full text (https://cris.maastrichtuniversity.nl/ws/files/72450406/schotmans_2010_conditional_asset_pricing_and_stock.pdf), read in memory, references and proofs removed (6,819 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no country momentum strategy: it tests factor models on 25 European size and book-to-market portfolios. The one long-short spread it builds that our data can approximate is small minus big, which it reports as a persistent European size premium, so it is tested with a small-cap ETF against a large-cap ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 2 caption, p. 173); our own choice: IEUS as the proxy for the smallest size quintile
- Rule 2: found in the paper (Table 2 caption, p. 173); our own choice: IEV as the proxy for the largest size quintile, with 100% of NAV on each side
- Rule 3: found in the paper (Table 2 caption, p. 173)

## Notes from extraction to coding
Return {IEUS: 1.0, IEV: -1.0} on every monthly decision date on which both tickers have a price. No lookback is needed. Gross exposure is exactly 2, the engine's limit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review europe-country-momentum-ls-bauer-2010 --match yes` (or `--match no --note "..."`)
