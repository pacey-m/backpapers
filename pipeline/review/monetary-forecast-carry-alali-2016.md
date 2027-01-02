# Monetary-Model Forecast Carry Trade on Dirham Pairs (`monetary-forecast-carry-alali-2016`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: The Use of Gulf Cooperation Council Currencies in Carry Trade: A Case Study of United Arab Emirates Dirham (Musaed Sulaiman AlAli, 2016). https://doi.org/10.5430/ijfr.v7n4p117
- Found by: openalex (`doi:10.5430/ijfr.v7n4p117#monetary-model-forecast-carry-trade`); text used: full text (https://www.sciedu.ca/journal/index.php/ijfr/article/download/9852/5980), read in memory, references and proofs removed (9,574 characters)
- One of several strategies in this paper: Monetary-model forecast carry trade: Monthly carry trade on the six dirham pairs in which the side is set by the sign of the expected return: the interest rate differential plus the exchange rate change forecast by a flexible-price monetary model (relative money supply, industrial production and interest rates).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The trade side depends on a monetary-model forecast that needs money supply and industrial production for each country, and the engine has neither. Two of the six currencies (KRW and SGD) are also unavailable.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.1, annual return: None, annual vol: None
- Where: Table 4, p. 124, column FC (forecasting-based strategy, average of six pairs). The paper does not say whether the figure is annualised. Its tables also disagree on the FC mean return (Table 4 shows 7.28, the text 3.44), so no return is recorded.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monetary-forecast-carry-alali-2016 --match yes` (or `--match no --note "..."`)
