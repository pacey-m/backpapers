# G10 Currency Momentum: One-Month Winners minus Losers (`fx-momentum-politicalrisk-filippou-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Global Political Risk and Currency Momentum (Ilias Filippou, Arie Eskenazi Gozluklu, Mark Taylor, 2018). https://doi.org/10.1017/s0022109018000686
- Found by: openalex (`doi:10.1017/s0022109018000686`); text used: full text (https://web.archive.org/web/2id_/https://wrap.warwick.ac.uk/96779/3/WRAP-global-political-risk-currency-momentum-Fillippou-2017.pdf), read in memory, references and proofs removed (10,697 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly winners-minus-losers currency momentum strategy whose signal is past currency excess return, which can be built from daily rates and interest differentials. The main version uses a 1-month formation period, not 3 months, and we trade it on the G10 part of the authors' 48-currency universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.66, annual return: 0.0629, annual vol: 0.0958
- Where: Table 2, Panel A, column WML with transaction costs (f=1, h=1), 48 currencies, January 1985 to January 2014. Before costs the same table gives a Sharpe ratio of 1.06, mean 10.18% and volatility 9.63%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Exchange Rate Data); our own choice: Restricting the universe to the nine non-dollar G10 currencies.
- Rule 2: found in the paper (Section 4, Currency Excess Returns); our own choice: Interest-rate differences stand in for the forward discount.
- Rule 3: found in the paper (Section 4, Momentum Portfolios)
- Rule 4: found in the paper (Section 4, Momentum Portfolios); our own choice: Holding 2 currencies in each extreme portfolio.
- Rule 5: found in the paper (Section 4, Momentum Portfolios)
- Rule 6: found in the paper (Section 4, Momentum Portfolios)

## Notes from extraction to coding
Month-end prices are the last session of each calendar month. For the previous month-end, use the last available price and rate difference on or before that date. Check the sign convention of the engine's pair rate difference: the signal needs the foreign rate minus the USD rate, so flip it for USD_XXX pairs if the engine reports base minus quote. Rank on currency excess returns (foreign currency against the dollar), not on raw pair returns, and flip the weight sign for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. Break ties by the order of the instrument list. Skip any currency with a missing signal. If fewer than 4 currencies have a signal, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-politicalrisk-filippou-2014 --match yes` (or `--match no --note "..."`)
