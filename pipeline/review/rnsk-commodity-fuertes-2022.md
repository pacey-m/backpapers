# Commodity Futures Option-Implied Skewness Long-Short (`rnsk-commodity-fuertes-2022`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk‐neutral skewness and commodity futures pricing (Ana-María Fuertes, Zhenya Liu, Weiqing Tang, 2022). https://doi.org/10.1002/fut.22308
- Found by: openalex (`doi:10.1002/fut.22308#risk-neutral-skewness-long-short`); text used: full text (https://openaccess.city.ac.uk/id/eprint/27562/1/Risk_Neutral_Skewness_and_Commodity_Futures_Pricing.pdf), read in memory, references and proofs removed (10,030 characters)
- One of several strategies in this paper: Risk-neutral skewness long-short: The paper's headline strategy: each week, buy the quartile of commodity futures with the highest option-implied skewness (Kozhan et al. measure, 30-day constant maturity) and short the lowest quartile. It needs futures options data.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is option-implied (risk-neutral) skewness, which needs prices of calls and puts across strikes on each commodity futures contract, and we have no options data. It is a distinct signal from the realized-skewness entry already in the library, so it is listed for reference.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.39, annual return: 0.1318, annual vol: None
- Where: Table 5, Panel A, HML column (weekly RNSK quartile long-short, Kozhan et al. measure, 2007-2016), as quoted in Section 5.3; before transaction costs as far as the text indicates.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rnsk-commodity-fuertes-2022 --match yes` (or `--match no --note "..."`)
