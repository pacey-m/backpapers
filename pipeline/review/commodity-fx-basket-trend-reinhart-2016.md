# Commodity Currency Basket Trend vs USD (10-Month SMA) (`commodity-fx-basket-trend-reinhart-2016`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Global Cycles: Capital Flows, Commodities, and Sovereign Defaults, 1815-2015 (Carmen Reinhart, Vincent Raymond Reinhart, Christoph Trebesch, 2016). https://doi.org/10.2139/ssrn.2744551
- Found by: openalex (`doi:10.2139/ssrn.2744551#commodity-currencies-vs-usd-on-commodity-cycle`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity currencies vs USD on commodity cycle: Monthly G10 FX rule. Go long AUD_USD, NZD_USD, USD_NOK-short and USD_CAD-short (commodity currencies against USD) when the commodity trend is up, and reverse when it is down. The trend is the 10-month SMA of month-end closes of an equal-weight basket of the traded currencies' own price series, since a commodity index cannot be used inside an all-FX universe.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper links commodity price cycles to capital flows and defaults. Its commodity-cycle idea can be tested with a monthly 10-month-SMA trend rule on a basket of G10 commodity currencies against USD, using only free FX data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end values of L computed from daily prices. Short USD_NOK and USD_CAD means negative weights on those pairs. Weights are fractions of NAV; sum of absolute weights is 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-fx-basket-trend-reinhart-2016 --match yes` (or `--match no --note "..."`)
