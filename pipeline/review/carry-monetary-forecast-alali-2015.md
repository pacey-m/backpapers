# Carry Trade Guided by a Monetary-Model Currency Forecast (Qatari Riyal) (`carry-monetary-forecast-alali-2015`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Carry Trade Profitability Using Pegged Currency: A Case of the Qatari Riyal (Musaed Sulaiman AlAli, Yaser A. AlKulaib, 2015). https://doi.org/10.5539/ijef.v7n10p215
- Found by: openalex (`doi:10.5539/ijef.v7n10p215#forecast-enhanced-carry-trade-monetary-model`); text used: full text (https://www.ccsenet.org/journal/index.php/ijef/article/download/51749/28559), read in memory, references and proofs removed (5,528 characters)
- One of several strategies in this paper: Forecast-enhanced carry trade (monetary model): Monthly on the same riyal pairs: go long or short according to the sign of the interest differential plus the exchange-rate change forecast by a flexible-price monetary model (money supply, industrial production and interest-rate differences).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's forecast comes from a monetary model that needs money supply and industrial production for each country, and neither is available. Without them only the interest differential is left, which would repeat the carry entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.32, annual return: 0.036, annual vol: None
- Where: Table 2 (cumulative results), FC column, p. 218: average over the six riyal pairs, 2001-2011. The paper does not say how the Sharpe ratio is annualised; it appears inconsistent with a standard annualisation, given an annual mean of 3.60% and a standard deviation of 2.56% that looks monthly. Check before publishing. The standard deviation is left out for that reason.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-monetary-forecast-alali-2015 --match yes` (or `--match no --note "..."`)
