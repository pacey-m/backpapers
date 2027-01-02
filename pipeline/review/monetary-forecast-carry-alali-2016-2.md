# Monetary-Model Forecast Carry on Saudi Riyal Pairs (`monetary-forecast-carry-alali-2016-2`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: The Profitability of Using Pegged Currencies in Carry Trade: A Case of Saudi Riyal (Musaed Sulaiman AlAli, Lamyaa S. AlAli, Fatema K. AlKhalifa, 2016). https://doi.org/10.11114/aef.v3i1.1306
- Found by: openalex (`doi:10.11114/aef.v3i1.1306#forecast-enhanced-riyal-carry-monetary-model`); text used: full text (https://redfame.com/journal/index.php/aef/article/download/1306/1326), read in memory, references and proofs removed (6,028 characters)
- One of several strategies in this paper: Forecast-enhanced riyal carry (monetary model): Monthly, take each riyal pair long or short by the sign of the interest-rate difference plus the exchange-rate change forecast by a flexible-price monetary model (relative money supply, industrial production and interest rates). It needs macro series that are not in our data.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal depends on a monetary exchange-rate model that needs monthly money supply and industrial production for each country, and we have neither. Dropping those inputs would leave a different forecast, mostly a repeat of the plain carry entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.095, annual return: 0.0316, annual vol: None
- Where: Table 2 (Cumulative Results), FC column, p. 106: forecasting-based strategy, simple average over the six pairs, not a combined portfolio. The paper does not state how the mean return or Sharpe ratio are annualised, and its standard deviations (about 30%) look unusually large for these pairs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monetary-forecast-carry-alali-2016-2 --match yes` (or `--match no --note "..."`)
